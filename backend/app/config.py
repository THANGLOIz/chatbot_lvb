"""Cấu hình tập trung. Đọc từ biến môi trường / file .env (không cần thư viện ngoài)."""
from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# Thư mục con của data/ == mức truy cập của tài liệu bên trong.
# Role nào được đọc thư mục nào (admin = tất cả).
ROLE_ACCESS: dict[str, list[str]] = {
    "employee": ["public", "internal"],
    "customer_service": ["public", "internal", "customers"],
    "hr": ["public", "internal", "hr"],
    "admin": ["*"],
}


def _load_dotenv(path: Path) -> None:
    if not path.exists():
        return
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        k, v = line.split("=", 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def _env(name: str, default: str) -> str:
    return os.environ.get(name, default)


@dataclass
class Settings:
    data_dir: Path = field(default_factory=lambda: (ROOT / _env("DATA_DIR", "data")).resolve())
    storage_dir: Path = field(default_factory=lambda: (ROOT / _env("STORAGE_DIR", "storage")).resolve())
    users_file: Path = field(default_factory=lambda: ROOT / "config" / "users.json")

    retrieval_mode: str = field(default_factory=lambda: _env("RETRIEVAL_MODE", "hybrid"))
    embed_model: str = field(default_factory=lambda: _env("EMBED_MODEL", "BAAI/bge-m3"))
    embed_device: str = field(default_factory=lambda: _env("EMBED_DEVICE", "auto"))

    ollama_url: str = field(default_factory=lambda: _env("OLLAMA_URL", "http://127.0.0.1:11434"))
    llm_model: str = field(default_factory=lambda: _env("LLM_MODEL", "qwen2.5:7b-instruct"))

    chunk_chars: int = field(default_factory=lambda: int(_env("CHUNK_CHARS", "900")))
    chunk_overlap: int = field(default_factory=lambda: int(_env("CHUNK_OVERLAP", "150")))
    top_k: int = field(default_factory=lambda: int(_env("TOP_K", "5")))
    context_chars: int = field(default_factory=lambda: int(_env("CONTEXT_CHARS", "6000")))

    secret_key: str = field(default_factory=lambda: _env("SECRET_KEY", ""), repr=False)
    token_ttl_hours: int = field(default_factory=lambda: int(_env("TOKEN_TTL_HOURS", "12")))
    cors_origins: list[str] = field(
        default_factory=lambda: [o.strip() for o in _env("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",") if o.strip()]
    )

    @property
    def use_vector(self) -> bool:
        return self.retrieval_mode in ("hybrid", "vector")

    @property
    def use_lexical(self) -> bool:
        return self.retrieval_mode in ("hybrid", "lexical")

    def allowed_access(self, role: str) -> list[str] | None:
        """None = không giới hạn (admin)."""
        levels = ROLE_ACCESS.get(role, ["public"])
        return None if "*" in levels else levels


def get_settings() -> Settings:
    _load_dotenv(ROOT / ".env")

    settings = Settings()

    #Kiem tra khoa bi mat
    if (
        len(settings.secret_key.strip()) <32
        or settings.secret_key == "change-me-please"
    ):
        raise ValueError (
            "SECRET_KEY không hợp lệ. "
            "Hãy cấu hình SECRET_KEY trong file .env"
        )
    #Kiem tra kich thuoc chunk
    if settings.chunk_chars <= 0:
        raise ValueError(
            "CHUNK_CHARS phải lớn hơn 0"
        )
    #Kiem tra phan chong lap
    if not 0 <= settings.chunk_overlap < settings.chunk_chars:
        raise ValueError(
            "CHUNK_OVERLAP phải >= 0 nhỏ hơn CHUNK_CHARS"
        )

    #Kiem tra số lượng kết quả tìm kiếm
    if not 1 <= settings.top_k <= 15:
        raise ValueError(
            "CONTEXT_CHARS phải lớn hơn 0"
        )

    #Kiem tra thoi gian token
    if settings.token_ttl_hours <= 0:
        raise ValueError(
            "TOKEN_TTL_HOURS phai lon hon 0"
        )

    #Kiem tra che do tim kiem
    if settings.retrieval_mode not in (
        "lexical",
        "vector",
        "hybrid"
    ):
        raise ValueError(
            "RETRIEVAL_MODE phai la lexical, vector hoac hybrid"
        )
    
    
    return Settings()
