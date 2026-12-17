"""Nạp dữ liệu từ data/ vào kho chunk (+ vector DB nếu bật).  Chạy: python -m scripts.ingest [--rebuild]"""
import argparse
import json

from app.config import get_settings
from app.ingestion.pipeline import run_ingest
from app.retrieval.chunk_store import ChunkStore


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rebuild", action="store_true", help="xoá và nạp lại toàn bộ")
    a = ap.parse_args()
    s = get_settings()
    chunks = ChunkStore(s.storage_dir / "chunks.jsonl")
    vector = embedder = None
    if s.use_vector:
        from app.retrieval.embedder import Embedder
        from app.retrieval.vector_store import VectorStore

        vector, embedder = VectorStore(s.storage_dir / "chroma"), Embedder(s.embed_model, s.embed_device)
    rep = run_ingest(s, chunks, vector, embedder, a.rebuild)
    print(json.dumps(rep, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
