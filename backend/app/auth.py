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

from .config import ROLE_ACCESS

#Băm mật khẩu
def hash_password(password: str, salt: bytes | None = None) -> dict:
    salt = salt or os.urandom(16)
    h = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
    return {"salt": salt.hex(), "hash": h.hex()}

#Kiểm tra mật khẩu
def verify_password(password: str, rec: dict) -> bool:
    h = hash_password(password, bytes.fromhex(rec["salt"]))["hash"]
    return hmac.compare_digest(h, rec["hash"])

#Đọc danh sách tài khoản
def load_users(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}


def save_users(path: Path, users: dict) -> None:
    path.parent.mkdir(parents= True, exist_ok= True)

    tmp = path.with_suffix(".tmp")

    tmp.write_text(
        json.dumps(
            users,
            ensure_ascii = False,
            indent = 2
        ),
        encoding = "utf-8"
    )
    tmp.replavce(path)

#Lưu tài khoản
def save_user(path: Path, username: str, password: str, role: str, name: str) -> None:

    username = username.strip()
    name = name.strip()

    if not username:
        raise ValueError( "Username khong duoc de trong")

    if not name:
        raise ValueError ("Ten nguoi dung khong duoc de trong")
    

    if not password:
        raise ValueError("Mat khau khong duoc de trong")

    if role not in ROLE_ACCESS:
        raise ValueError (f"Role khong hop le: {role}")

    
    users = load_users(path)

    old_user = users.get(username)

    token_version = (
        old_user.get("token_version", 1 ) + 1
        if old_user is not None
        else 1
    )

    users[username] = {"name": name, "role": role,
                       "is_active": (
                           old_user.get("is_active", True)
                           if old_user is not None
                           else True
                       ),
                        "token_version": token_version,
                        **hash_password(password)
                    }
    save_users(path, users)

    # path.parent.mkdir(parents=True, exist_ok=True)
    # path.write_text(json.dumps(users, ensure_ascii=False, indent=2), encoding="utf-8")


def set_user_active(
        path: Path,
        username: str,
        active: bool
) -> None:

    users = load_users(path)

    if username not in users:
        raise ValueError ("Tai khoan khong ton tai")

    user = users [username]

    user ["is_active"] = active

    user["token_version"] = (
        user.get("token_version", 1) + 1
    )

    save_users(path, users)

def revoke_user_tokens(
        path: Path,
        username: str
) -> None:
    users = load_users(path)

    if username not in users:
        raise ValueError("Tai khoan khong ton tai")
    user = users[username]

    user["token_version"] = (
        user.get("token_version", 1) + 1
    )

    save_users(path, users)

#Mã hóa Base64
def _b64(b: bytes) -> str:
    return base64.urlsafe_b64encode(b).decode().rstrip("=")

#Giải mã Base64
def _unb64(s: str) -> bytes:
    return base64.urlsafe_b64decode(s + "=" * (-len(s) % 4))


#Tạo Token
def make_token(secret: str, username: str, role: str, name: str, ttl_hours: int, token_version: int = 1) -> str:
    now = int (time.time())

    payload = {
        "sub": username,
        "role": role,
        "name": name,
        "iat": now,
        "exp": now+ttl_hours *3600,
        "ver": token_version
    }

    body = _b64(
        json.dumps(payload).encode("utf-8")
    )

    sig = _b64(
        hmac.new(
            secret.encode(),
            body.encode(),
            hashlib.sha256
        ).digest()
    )

    return f"{body}.{sig}"

#Xac minh token
def read_token(secret: str, token: str) -> dict | None:
    try:
        body, sig = token.split(".", 1)
        good = _b64(hmac.new(secret.encode(), body.encode(), hashlib.sha256).digest())
        if not hmac.compare_digest(sig, good):
            return None
        data = json.loads(_unb64(body))

        if not isinstance(data.get("sub"), str):
            return None
        if not data["sub"]:
            return None
        if type(data.get("exp")) is not int:
            return None
        if data["exp"] <= time.time():
            return None
        if type(data.get("ver"))is not int:
            return None

        if data["ver"] < 1:
            return None
    except (ValueError, TypeError, UnicodeError ):
        return None
