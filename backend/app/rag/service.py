"""Điều phối RAG: câu hỏi -> truy xuất (có phân quyền) -> dựng prompt -> LLM -> câu trả lời + nguồn."""
from __future__ import annotations

from typing import Iterator

from ..config import Settings
from ..llm.ollama import OllamaClient
from ..retrieval.retriever import Hit, Retriever
from ..retrieval.text import detect_lang
from .prompt import NOT_FOUND, system_prompt, user_prompt


def _source_view(i: int, h: Hit) -> dict:
    c = h.chunk
    return {"id": i, "source": c["source"], "title": c["title"], "location": c["location"],
            "access": c["access"], "score": round(h.score, 4), "via": h.via, "snippet": c["text"][:300]}


class RagService:
    def __init__(self, settings: Settings, retriever: Retriever, llm: OllamaClient) -> None:
        self.s, self.retriever, self.llm = settings, retriever, llm

    def _retrieval_query(self, question: str, history: list[dict]) -> str:
        # Câu hỏi quá ngắn ("còn kỳ hạn 12 tháng?") -> ghép thêm câu hỏi người dùng trước đó để tìm đúng ngữ cảnh
        if history and len(question.split()) < 6:
            prev = [m["content"] for m in history if m.get("role") == "user"]
            if prev:
                return prev[-1] + " " + question
        return question

    def prepare(self, question: str, role: str, history: list[dict] | None = None, top_k: int | None = None):
        history = history or []
        lang = detect_lang(question)
        hits = self.retriever.search(self._retrieval_query(question, history), role, top_k)
        picked, used = [], 0
        for h in hits:  # cắt theo ngân sách ngữ cảnh để vừa num_ctx của model
            if used + len(h.chunk["text"]) > self.s.context_chars and picked:
                break
            picked.append(h)
            used += len(h.chunk["text"])
        return lang, picked

    def _messages(self, question: str, lang: str, hits: list[Hit], history: list[dict]) -> list[dict]:
        msgs = [{"role": "system", "content": system_prompt(lang)}]
        msgs += [m for m in history[-6:] if m.get("role") in ("user", "assistant")]
        msgs.append({"role": "user", "content": user_prompt(question, [h.chunk for h in hits])})
        return msgs

    def answer(self, question: str, role: str, history: list[dict] | None = None, top_k: int | None = None) -> dict:
        history = history or []
        lang, hits = self.prepare(question, role, history, top_k)
        if not hits:
            return {"answer": NOT_FOUND.get(lang, NOT_FOUND["en"]), "language": lang, "sources": []}
        text = self.llm.chat(self._messages(question, lang, hits, history))
        return {"answer": text.strip(), "language": lang, "sources": [_source_view(i, h) for i, h in enumerate(hits, 1)]}

    def stream(self, question: str, role: str, history: list[dict] | None = None, top_k: int | None = None) -> Iterator[dict]:
        history = history or []
        lang, hits = self.prepare(question, role, history, top_k)
        if not hits:
            yield {"type": "token", "text": NOT_FOUND.get(lang, NOT_FOUND["en"])}
            yield {"type": "sources", "sources": []}
            return
        for piece in self.llm.stream(self._messages(question, lang, hits, history)):
            yield {"type": "token", "text": piece}
        yield {"type": "sources", "sources": [_source_view(i, h) for i, h in enumerate(hits, 1)]}
