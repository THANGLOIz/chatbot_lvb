"""Xử lý văn bản đa ngôn ngữ (Lào / Việt / Anh): nhận diện ngôn ngữ + tách token cho BM25."""
from __future__ import annotations

import re
import unicodedata

_LAO_RUN = re.compile(r"[\u0E80-\u0EFF]+")
_WORD = re.compile(r"[^\W_]+", re.UNICODE)
_VI_MARKS = re.compile(r"[ăâêôơưđĂÂÊÔƠƯĐ]|[\u0300\u0301\u0303\u0309\u0323]")


def strip_accents(s: str) -> str:
    nfd = unicodedata.normalize("NFD", s)
    out = "".join(c for c in nfd if unicodedata.category(c) != "Mn")
    return out.replace("đ", "d").replace("Đ", "D")


def detect_lang(text: str) -> str:
    """'lo' | 'vi' | 'en' — heuristic theo bảng chữ, đủ dùng để chọn ngôn ngữ trả lời."""
    sample = text[:2000]
    lao = sum(len(m) for m in _LAO_RUN.findall(sample))
    letters = sum(ch.isalpha() for ch in sample) or 1
    if lao / letters > 0.25:
        return "lo"
    nfd = unicodedata.normalize("NFD", sample)
    if len(_VI_MARKS.findall(nfd)) >= 2:
        return "vi"
    return "en"


def tokenize(text: str) -> list[str]:
    """Lào không có dấu cách giữa từ => dùng n-gram ký tự (2,3). Các chữ khác: tách từ, bỏ dấu."""
    text = unicodedata.normalize("NFC", text).lower()
    tokens: list[str] = []
    for run in _LAO_RUN.findall(text):
        for n in (2, 3):
            tokens.extend(run[i : i + n] for i in range(max(len(run) - n + 1, 0)))
        if len(run) == 1:
            tokens.append(run)
    rest = _LAO_RUN.sub(" ", text)
    tokens.extend(_WORD.findall(strip_accents(rest)))
    return tokens
