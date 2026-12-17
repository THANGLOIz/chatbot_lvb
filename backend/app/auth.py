"""Đăng nhập đơn giản chạy local: mật khẩu PBKDF2, token HMAC có hạn (không cần thư viện ngoài).
Khi lên server nội bộ nên thay bằng SSO/LDAP của ngân hàng."""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import time
from pathlib import Path


def hash_password(password: str, salt: bytes | None = None) -> dict:
    salt = salt or os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
    return {"salt": salt.hex(), "hash": h.hex()}


def verify_password(password: str, rec: dict) -> bool:
    h = hash_password(password, bytes.fromhex(rec["salt"]))["hash"]
    return hmac.compare_digest(h, rec["hash"])


def load_users(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save_user(path: Path, username: str, password: str, role: str, name: str) -> None:
    users = load_users(path)
    users[username] = {"name": name, "role": role, **hash_password(password)}
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")


def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")


def _unb64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


def make_token(secret: str, username: str, role: str, name: str, ttl_hours: int) -> str:
    body = _b64(json.dumps({"sub": username, "role": role, "name": name, "exp": int(time.time()) + ttl_hours * 3600}).encode())
    sig = _b64(hmac.new(secret.encode(), body.encode(), hashlib.sha256).digest())
    return f"{body}.{sig}"


def read_token(secret: str, token: str) -> dict | None:
    try:
        body, sig = token.split(".", 1)
        good = _b64(hmac.new(secret.encode(), body.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(sig, good):
            return None
        data = json.loads(_unb64(body))
        return data if data["exp"] > time.time() else None
    except Exception:
        return None
