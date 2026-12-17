"""Hybrid retrieval: BM25 + vector, hợp nhất bằng Reciprocal Rank Fusion; lọc quyền truy cập TRƯỚC khi trả về."""
from __future__ import annotations

from dataclasses import dataclass, field

from ..config import Settings
from .bm25 import BM25
from .chunk_store import ChunkStore


@dataclass
class Hit:
    chunk: dict
    score: float
    via: list[str] = field(default_factory=list)


class Retriever:
    def __init__(self, settings: Settings, chunks: ChunkStore, vector=None, embedder=None) -> None:
        self.s, self.chunks, self.vector, self.embedder = settings, chunks, vector, embedder
        self._bm25 = BM25()
        self._bm25_version = -1

    def _ensure_bm25(self) -> None:
        if self._bm25_version != self.chunks.version:
            ids = list(self.chunks.chunks)
            self._bm25.build(ids, [self.chunks.chunks[i]["header"] + "\n" + self.chunks.chunks[i]["text"] for i in ids])
            self._bm25_version = self.chunks.version

    def search(self, query: str, role: str, top_k: int | None = None, pool: int = 20) -> list[Hit]:
        top_k = top_k or self.s.top_k
        allowed = self.s.allowed_access(role)
        ok = (lambda cid: True) if allowed is None else (lambda cid: self.chunks.chunks[cid]["access"] in allowed)

        ranked: dict[str, dict[str, int]] = {}
        if self.s.use_lexical:
            self._ensure_bm25()
            for rank, (cid, _) in enumerate(self._bm25.search(query, pool, ok)):
                ranked.setdefault(cid, {})["bm25"] = rank
        if self.s.use_vector and self.vector is not None and self.embedder is not None:
            qv = self.embedder.embed([query], is_query=True)[0]
            for rank, (cid, _) in enumerate(self.vector.query(qv, pool, allowed)):
                if cid in self.chunks.chunks:
                    ranked.setdefault(cid, {})["vector"] = rank

        hits = []
        for cid, ranks in ranked.items():
            score = sum(1.0 / (60 + r) for r in ranks.values())  # RRF
            hits.append(Hit(self.chunks.chunks[cid], score, sorted(ranks)))
        hits.sort(key=lambda h: h.score, reverse=True)
        return hits[:top_k]
