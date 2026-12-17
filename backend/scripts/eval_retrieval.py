"""Kiểm tra CHẤT LƯỢNG TRUY XUẤT + PHÂN QUYỀN (không cần LLM). Chạy: python -m scripts.eval_retrieval"""
import json
import sys
from pathlib import Path

from app.config import get_settings
from app.retrieval.chunk_store import ChunkStore
from app.retrieval.retriever import Retriever

QFILE = Path(__file__).resolve().parent.parent / "tests" / "eval_questions.json"


def evaluate(settings, retriever, questions, top_k=5, verbose=True) -> tuple[int, int]:
    ok = 0
    for item in questions:
        hits = retriever.search(item["q"], item["role"], top_k)
        srcs = [h.chunk["source"] for h in hits]
        if "forbid_access" in item:
            leaked = [h.chunk["source"] for h in hits if h.chunk["access"] in item["forbid_access"]]
            passed, note = not leaked, f"rò rỉ: {leaked}" if leaked else "không rò rỉ dữ liệu cấm"
        else:
            pos = next((i for i, h in enumerate(hits, 1) if item["expect_source"] in h.chunk["source"] and item["expect_text"] in h.chunk["text"]), None)
            passed, note = pos is not None, f"đúng ở hạng {pos}" if pos else f"KHÔNG thấy; top={srcs[:3]}"
        ok += passed
        if verbose:
            print(f"{'PASS' if passed else 'FAIL'} [{item['role']:<16}] {item['q'][:55]:<55} -> {note}")
    return ok, len(questions)


if __name__ == "__main__":
    s = get_settings()
    chunks = ChunkStore(s.storage_dir / "chunks.jsonl")
    if not chunks.chunks:
        sys.exit("Chưa có dữ liệu. Chạy: python -m scripts.ingest")
    vector = embedder = None
    if s.use_vector:
        from app.retrieval.embedder import Embedder
        from app.retrieval.vector_store import VectorStore

        vector, embedder = VectorStore(s.storage_dir / "chroma"), Embedder(s.embed_model, s.embed_device)
    ok, n = evaluate(s, Retriever(s, chunks, vector, embedder), json.loads(QFILE.read_text(encoding="utf-8")))
    print(f"\nKết quả: {ok}/{n} đạt (mode={s.retrieval_mode})")
    sys.exit(0 if ok == n else 1)
