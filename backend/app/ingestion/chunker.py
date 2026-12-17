"""Cắt văn bản thành chunk ~chunk_chars ký tự, ưu tiên ranh giới đoạn/dòng; có overlap cho văn xuôi."""
from __future__ import annotations

import re


def _hard_split(piece: str, limit: int) -> list[str]:
    out: list[str] = []
    while len(piece) > limit:
        cut = max(piece.rfind(" ", 0, limit), piece.rfind("。", 0, limit))
        if cut < limit * 0.5:  # Lào/Trung không có dấu cách -> cắt cứng
            cut = limit
        out.append(piece[:cut].strip())
        piece = piece[cut:].strip()
    if piece:
        out.append(piece)
    return out


def split_text(text: str, max_chars: int = 900, overlap: int = 150, table: bool = False) -> list[str]:
    text = text.strip()
    if not text:
        return []
    if len(text) <= max_chars:
        return [text]

    # Đơn vị nhỏ nhất: dòng (bảng) hoặc đoạn (văn xuôi), rồi câu nếu còn dài
    pieces: list[str] = []
    units = text.split("\n") if table else re.split(r"\n\s*\n", text)
    for u in units:
        u = u.strip()
        if not u:
            continue
        if len(u) <= max_chars:
            pieces.append(u)
            continue
        sentences = re.split(r"(?<=[.!?។。])\s+|\n", u)
        for s in sentences:
            pieces.extend(_hard_split(s.strip(), max_chars) if len(s) > max_chars else ([s.strip()] if s.strip() else []))

    sep = "\n" if table else "\n"
    chunks: list[str] = []
    cur: list[str] = []
    cur_len = 0
    for p in pieces:
        add = len(p) + (len(sep) if cur else 0)
        if cur and cur_len + add > max_chars:
            chunks.append(sep.join(cur))
            # overlap: giữ lại vài đơn vị cuối của chunk trước
            keep: list[str] = []
            if not table and overlap > 0:
                total = 0
                for q in reversed(cur):
                    if total + len(q) > overlap:
                        break
                    keep.insert(0, q)
                    total += len(q) + 1
            cur, cur_len = keep[:], sum(len(q) + 1 for q in keep)
            add = len(p) + (len(sep) if cur else 0)
        cur.append(p)
        cur_len += add
    if cur:
        chunks.append(sep.join(cur))
    return chunks
