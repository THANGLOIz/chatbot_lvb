"""BM25 thuần Python (không phụ thuộc thư viện ngoài). Mạnh với tên riêng, mã số, số tiền, tiếng Lào (n-gram)."""
from __future__ import annotations

import math
from collections import Counter, defaultdict
from typing import Callable

from .text import tokenize


class BM25:
    def __init__(self, k1: float = 1.5, b: float = 0.75) -> None:
        self.k1, self.b = k1, b
        self.ids: list[str] = []
        self.doc_len: list[int] = []
        self.postings: dict[str, list[tuple[int, int]]] = defaultdict(list)
        self.avg_len = 0.0

    def build(self, ids: list[str], texts: list[str]) -> None:
        self.ids = list(ids)
        self.doc_len = []
        self.postings = defaultdict(list)
        for idx, text in enumerate(texts):
            toks = tokenize(text)
            self.doc_len.append(len(toks))
            for term, tf in Counter(toks).items():
                self.postings[term].append((idx, tf))
        self.avg_len = (sum(self.doc_len) / len(self.doc_len)) if self.doc_len else 0.0

    def search(self, query: str, top_n: int = 20, allow: Callable[[str], bool] | None = None) -> list[tuple[str, float]]:
        n_docs = len(self.ids)
        if not n_docs:
            return []
        scores: dict[int, float] = defaultdict(float)
        for term in set(tokenize(query)):
            plist = self.postings.get(term)
            if not plist:
                continue
            df = len(plist)
            idf = math.log(1 + (n_docs - df + 0.5) / (df + 0.5))
            for idx, tf in plist:
                denom = tf + self.k1 * (1 - self.b + self.b * self.doc_len[idx] / (self.avg_len or 1))
                scores[idx] += idf * tf * (self.k1 + 1) / denom
        ranked = sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
        out: list[tuple[str, float]] = []
        for idx, sc in ranked:
            cid = self.ids[idx]
            if allow is None or allow(cid):
                out.append((cid, sc))
                if len(out) >= top_n:
                    break
        return out
