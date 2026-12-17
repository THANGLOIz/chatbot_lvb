"""Pipeline nạp dữ liệu: quét data/ -> đọc -> cắt chunk -> (embedding) -> lưu. Nạp tăng dần theo SHA-256 của file."""
from __future__ import annotations

import hashlib
import json
import logging
from collections import Counter
from pathlib import Path

from ..config import Settings
from ..retrieval.chunk_store import ChunkStore
from ..retrieval.text import detect_lang
from .chunker import split_text
from .loaders import SUPPORTED, load_file

log = logging.getLogger("ingest")


def doc_id_of(rel: str) -> str:
    return hashlib.sha1(rel.encode("utf-8")).hexdigest()[:16]


def scan(data_dir: Path):
    for p in sorted(data_dir.rglob("*")):
        if p.is_file() and p.suffix.lower() in SUPPORTED and not p.name.startswith(("~$", ".")):
            yield p


def access_of(data_dir: Path, path: Path) -> str:
    parts = path.relative_to(data_dir).parts
    return parts[0] if len(parts) > 1 else "internal"  # file để ngoài thư mục con => mặc định nội bộ


def build_chunks(settings: Settings, path: Path, rel: str, access: str) -> list[dict]:
    doc = load_file(path)
    did = doc_id_of(rel)
    recs: list[dict] = []
    n = 0
    for sec in doc.sections:
        parts = split_text(sec.text, settings.chunk_chars, 0 if sec.is_table else settings.chunk_overlap, sec.is_table)
        for part in parts:
            header = f"{doc.title}" + (f" — {sec.location}" if sec.location else "")
            recs.append({
                "id": f"{did}:{n}", "doc_id": did, "source": rel, "title": doc.title,
                "location": sec.location, "access": access, "lang": detect_lang(part),
                "header": header, "text": part,
            })
            n += 1
    return recs


def run_ingest(settings: Settings, chunks: ChunkStore, vector=None, embedder=None, rebuild: bool = False) -> dict:
    settings.storage_dir.mkdir(parents=True, exist_ok=True)
    mpath = settings.storage_dir / "manifest.json"
    manifest: dict = json.loads(mpath.read_text(encoding="utf-8")) if mpath.exists() else {}
    want_vec = vector is not None
    if manifest.get("_vector") != want_vec and manifest:
        rebuild = True  # đổi chế độ lexical <-> hybrid thì nạp lại toàn bộ
    if rebuild:
        chunks.clear()
        if vector is not None:
            vector.reset()
        manifest = {}
    files: dict = manifest.get("files", {})

    report = {"added": [], "updated": [], "removed": [], "unchanged": 0, "errors": [], "formats": Counter()}
    current: dict[str, tuple[Path, str]] = {}
    for p in scan(settings.data_dir):
        rel = p.relative_to(settings.data_dir).as_posix()
        current[rel] = (p, hashlib.sha256(p.read_bytes()).hexdigest())

    for rel in [r for r in files if r not in current]:
        did = doc_id_of(rel)
        chunks.remove_doc(did)
        if vector is not None:
            vector.delete_doc(did)
        del files[rel]
        report["removed"].append(rel)

    for rel, (p, digest) in current.items():
        if files.get(rel) == digest:
            report["unchanged"] += 1
            continue
        try:
            recs = build_chunks(settings, p, rel, access_of(settings.data_dir, p))
            did = doc_id_of(rel)
            existed = rel in files
            chunks.remove_doc(did)
            if vector is not None:
                vector.delete_doc(did)
            chunks.add(recs)
            if vector is not None and recs:
                for i in range(0, len(recs), 64):
                    batch = recs[i : i + 64]
                    texts = [r["header"] + "\n" + r["text"] for r in batch]
                    vector.add(
                        [r["id"] for r in batch], embedder.embed(texts), [r["text"] for r in batch],
                        [{"doc_id": r["doc_id"], "access": r["access"], "source": r["source"]} for r in batch],
                    )
            files[rel] = digest
            report["updated" if existed else "added"].append(f"{rel} ({len(recs)} chunk)")
            report["formats"][p.suffix.lower()] += 1
        except Exception as e:  # 1 file lỗi không làm hỏng cả lần nạp
            log.exception("Lỗi khi nạp %s", rel)
            report["errors"].append(f"{rel}: {e}")

    chunks.save()
    mpath.write_text(json.dumps({"_vector": want_vec, "files": files}, ensure_ascii=False, indent=1), encoding="utf-8")
    report["formats"] = dict(report["formats"])
    report["total_chunks"] = len(chunks.chunks)
    return report
