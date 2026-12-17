"""FastAPI backend cho LVB RAG Chatbot (chạy local). Chạy: uvicorn app.main:app --reload --port 8000"""
from __future__ import annotations

import json
import logging

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field

from . import auth
from .config import Settings, get_settings
from .ingestion.pipeline import run_ingest
from .llm.ollama import LLMUnavailable, OllamaClient
from .rag.service import RagService
from .retrieval.chunk_store import ChunkStore
from .retrieval.embedder import Embedder
from .retrieval.retriever import Retriever

logging.basicConfig(level=logging.INFO)
settings: Settings = get_settings()

chunks = ChunkStore(settings.storage_dir / "chunks.jsonl")
embedder = Embedder(settings.embed_model, settings.embed_device) if settings.use_vector else None
vector = None
if settings.use_vector:
    from .retrieval.vector_store import VectorStore

    vector = VectorStore(settings.storage_dir / "chroma")
llm = OllamaClient(settings.ollama_url, settings.llm_model)
retriever = Retriever(settings, chunks, vector, embedder)
rag = RagService(settings, retriever, llm)

app = FastAPI(title="LVB RAG Chatbot", version="0.1.0")
app.add_middleware(CORSMiddleware, allow_origins=settings.cors_origins, allow_methods=["*"], allow_headers=["*"])

# Thay toàn bộ hàm current_user cũ bằng đoạn này
bearer = HTTPBearer(auto_error=False)

# ---------- auth ----------
def current_user(cred: HTTPAuthorizationCredentials | None = Depends(bearer)) -> dict:
    token = (cred.credentials if cred else "").strip().strip('"')
    data = auth.read_token(settings.secret_key, token) if token else None
    if not data:
        raise HTTPException(401, "Chưa đăng nhập hoặc phiên đã hết hạn")
    return data


def admin_user(user: dict = Depends(current_user)) -> dict:
    if user["role"] != "admin":
        raise HTTPException(403, "Chỉ admin")
    return user


class LoginIn(BaseModel):
    username: str
    password: str


class ChatIn(BaseModel):
    question: str = Field(min_length=1, max_length=2000)
    history: list[dict] = []
    top_k: int | None = Field(default=None, ge=1, le=15)


@app.post("/auth/login")
def login(body: LoginIn):
    rec = auth.load_users(settings.users_file).get(body.username)
    if not rec or not auth.verify_password(body.password, rec):
        raise HTTPException(401, "Sai tài khoản hoặc mật khẩu")
    token = auth.make_token(settings.secret_key, body.username, rec["role"], rec["name"], settings.token_ttl_hours)
    return {"token": token, "username": body.username, "name": rec["name"], "role": rec["role"]}


@app.get("/auth/me")
def me(user: dict = Depends(current_user)):
    return {"username": user["sub"], "name": user["name"], "role": user["role"]}


# ---------- chat ----------
@app.post("/chat")
def chat(body: ChatIn, user: dict = Depends(current_user)):
    try:
        return rag.answer(body.question, user["role"], body.history, body.top_k)
    except LLMUnavailable as e:
        raise HTTPException(503, str(e))


@app.post("/chat/stream")
def chat_stream(body: ChatIn, user: dict = Depends(current_user)):
    def gen():
        try:
            for ev in rag.stream(body.question, user["role"], body.history, body.top_k):
                yield f"data: {json.dumps(ev, ensure_ascii=False)}\n\n"
        except LLMUnavailable as e:
            yield f"data: {json.dumps({'type': 'error', 'message': str(e)}, ensure_ascii=False)}\n\n"
        yield "data: {\"type\": \"done\"}\n\n"

    return StreamingResponse(gen(), media_type="text/event-stream")


# ---------- kiểm thử retrieval (không cần LLM) ----------
@app.post("/debug/search")
def debug_search(body: ChatIn, user: dict = Depends(current_user)):
    hits = retriever.search(body.question, user["role"], body.top_k)
    return [{"score": round(h.score, 4), "via": h.via, "source": h.chunk["source"], "location": h.chunk["location"],
             "access": h.chunk["access"], "text": h.chunk["text"]} for h in hits]


# ---------- quản trị dữ liệu ----------
@app.post("/admin/ingest")
def ingest(rebuild: bool = False, _: dict = Depends(admin_user)):
    return run_ingest(settings, chunks, vector, embedder, rebuild)


@app.get("/admin/documents")
def documents(_: dict = Depends(admin_user)):
    return chunks.documents()


@app.get("/health")
def health():
    return {"status": "ok", "retrieval_mode": settings.retrieval_mode, "chunks": len(chunks.chunks),
            "vectors": vector.count() if vector else None, "llm_model": settings.llm_model, "llm_up": llm.is_up()}
