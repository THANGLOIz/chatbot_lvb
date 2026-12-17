"""Kho chunk (nguồn dữ liệu gốc của hệ thống): lưu JSONL trong storage/. BM25 và vector DB đều dựng từ đây."""
from __future__ import annotations

import json
from pathlib import Path


class ChunkStore:
    def __init__(self, path: Path) -> None:
        self.path = path
        self.chunks: dict[str, dict] = {}
        self.version = 0
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    rec = json.loads(line)
                    self.chunks[rec["id"]] = rec

    def add(self, recs: list[dict]) -> None:
        for r in recs:
            self.chunks[r["id"]] = r
        self.version += 1

    def remove_doc(self, doc_id: str) -> list[str]:
        ids = [cid for cid, r in self.chunks.items() if r["doc_id"] == doc_id]
        for cid in ids:
            del self.chunks[cid]
        if ids:
            self.version += 1
        return ids

    def clear(self) -> None:
        self.chunks.clear()
        self.version += 1

    def save(self) -> None:
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_suffix(".tmp")
        with tmp.open("w", encoding="utf-8") as f:
            for r in self.chunks.values():
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        tmp.replace(self.path)

    def documents(self) -> list[dict]:
        docs: dict[str, dict] = {}
        for r in self.chunks.values():
            d = docs.setdefault(r["doc_id"], {"source": r["source"], "title": r["title"], "access": r["access"], "chunks": 0})
            d["chunks"] += 1
        return sorted(docs.values(), key=lambda d: d["source"])
