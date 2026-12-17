"""ChromaDB chạy local (PersistentClient, không cần server/Docker)."""
from __future__ import annotations

from pathlib import Path


class VectorStore:
    def __init__(self, path: Path, name: str = "lvb_docs") -> None:
        import chromadb

        path.mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(path))
        self.name = name
        self.col = self.client.get_or_create_collection(name, metadata={"hnsw:space": "cosine"})

    def add(self, ids: list[str], embeddings: list[list[float]], documents: list[str], metadatas: list[dict]) -> None:
        self.col.upsert(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)

    def delete_doc(self, doc_id: str) -> None:
        self.col.delete(where={"doc_id": doc_id})

    def reset(self) -> None:
        self.client.delete_collection(self.name)
        self.col = self.client.get_or_create_collection(self.name, metadata={"hnsw:space": "cosine"})

    def count(self) -> int:
        return self.col.count()

    def query(self, embedding: list[float], n: int, allowed_access: list[str] | None) -> list[tuple[str, float]]:
        if self.col.count() == 0:
            return []
        where = {"access": {"$in": allowed_access}} if allowed_access is not None else None
        res = self.col.query(query_embeddings=[embedding], n_results=n, where=where)
        ids, dists = res["ids"][0], res["distances"][0]
        return [(i, 1.0 - d) for i, d in zip(ids, dists)]  # cosine similarity
