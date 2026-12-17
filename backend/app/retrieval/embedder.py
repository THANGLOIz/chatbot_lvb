"""Embedding đa ngôn ngữ chạy local (sentence-transformers). Nạp lười: chế độ lexical không cần tải model."""
from __future__ import annotations


class Embedder:
    def __init__(self, model_name: str, device: str = "auto") -> None:
        self.model_name, self.device = model_name, device
        self._model = None

    def _load(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer

            device = self.device
            if device == "auto":
                import torch

                device = "cuda" if torch.cuda.is_available() else "cpu"
            self._model = SentenceTransformer(self.model_name, device=device)
            if device == "cuda":
                self._model.half()  # tiết kiệm VRAM (RTX 2060 ~6GB)
        return self._model

    def embed(self, texts: list[str], is_query: bool = False) -> list[list[float]]:
        if "e5" in self.model_name.lower():
            texts = [("query: " if is_query else "passage: ") + t for t in texts]
        vecs = self._load().encode(texts, batch_size=16, normalize_embeddings=True, show_progress_bar=False)
        return vecs.tolist()
