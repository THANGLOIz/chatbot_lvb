"""Đọc nhiều định dạng file -> LoadedDoc(title, sections). Mỗi loader chỉ làm 1 việc: lấy văn bản + vị trí (trang/sheet/slide/mục)."""
from __future__ import annotations

import csv
import io
import json
import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable


@dataclass
class Section:
    text: str
    location: str = ""      # "trang 3", "sheet Phi", "slide 2", "Mục > Tiểu mục"
    is_table: bool = False  # bảng/dòng dữ liệu: chunk theo dòng, không overlap


@dataclass
class LoadedDoc:
    title: str
    sections: list[Section] = field(default_factory=list)


def _read_text(path: Path) -> str:
    raw = path.read_bytes()
    for enc in ("utf-8-sig", "utf-16", "cp1258", "latin-1"):
        try:
            return raw.decode(enc)
        except (UnicodeDecodeError, UnicodeError):
            continue
    return raw.decode("utf-8", errors="replace")


def _row_line(headers: list[str], values: list[str]) -> str:
    pairs = []
    for i, v in enumerate(values):
        v = str(v).strip() if v is not None else ""
        if not v:
            continue
        h = headers[i] if i < len(headers) and headers[i] else f"cột{i+1}"
        pairs.append(f"{h}: {v}")
    return " | ".join(pairs)


# ---------- text / markdown ----------
def load_text(path: Path) -> LoadedDoc:
    return LoadedDoc(path.stem, [Section(_read_text(path))])


def load_markdown(path: Path) -> LoadedDoc:
    text = _read_text(path)
    doc = LoadedDoc(path.stem)
    stack: list[tuple[int, str]] = []
    buf: list[str] = []

    def flush() -> None:
        body = "\n".join(buf).strip()
        if body:
            doc.sections.append(Section(body, " > ".join(h for _, h in stack)))
        buf.clear()

    for line in text.splitlines():
        m = re.match(r"^(#{1,6})\s+(.*)", line)
        if m:
            flush()
            level, title = len(m.group(1)), m.group(2).strip()
            while stack and stack[-1][0] >= level:
                stack.pop()
            stack.append((level, title))
            if level == 1 and doc.title == path.stem:
                doc.title = title
        else:
            buf.append(line)
    flush()
    return doc


# ---------- csv / json ----------
def load_csv(path: Path) -> LoadedDoc:
    text = _read_text(path)
    try:
        dialect = csv.Sniffer().sniff(text[:4096], delimiters=",;\t|")
    except csv.Error:
        dialect = csv.excel
    rows = list(csv.reader(io.StringIO(text), dialect))
    rows = [r for r in rows if any(c.strip() for c in r)]
    if not rows:
        return LoadedDoc(path.stem)
    headers = [h.strip() for h in rows[0]]
    lines = [_row_line(headers, r) for r in rows[1:]]
    return LoadedDoc(path.stem, [Section("\n".join(l for l in lines if l), "bảng", True)])


def _flatten(obj, prefix="") -> list[str]:
    out: list[str] = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            out.extend(_flatten(v, f"{prefix}.{k}" if prefix else str(k)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            out.extend(_flatten(v, f"{prefix}[{i}]"))
    else:
        out.append(f"{prefix}: {obj}")
    return out


def load_json(path: Path) -> LoadedDoc:
    data = json.loads(_read_text(path))
    doc = LoadedDoc(path.stem)
    if isinstance(data, list) and data and all(isinstance(x, dict) for x in data):
        lines = [" | ".join(f"{k}: {v}" for k, v in row.items() if v not in (None, "")) for row in data]
        doc.sections.append(Section("\n".join(lines), "danh sách", True))
    elif isinstance(data, dict) and any(isinstance(v, list) and v and all(isinstance(x, dict) for x in v) for v in data.values()):
        for key, val in data.items():
            if isinstance(val, list) and val and all(isinstance(x, dict) for x in val):
                lines = [" | ".join(f"{k}: {v}" for k, v in row.items() if v not in (None, "")) for row in val]
                doc.sections.append(Section("\n".join(lines), str(key), True))
            else:
                doc.sections.append(Section("\n".join(_flatten(val, str(key))), "thông tin chung", True))
    else:
        doc.sections.append(Section("\n".join(_flatten(data)), "", True))
    return doc


# ---------- html ----------
def load_html(path: Path) -> LoadedDoc:
    from bs4 import BeautifulSoup

    soup = BeautifulSoup(_read_text(path), "lxml")
    for tag in soup(["script", "style", "nav", "footer", "noscript"]):
        tag.decompose()
    title = soup.title.get_text(strip=True) if soup.title else path.stem
    doc = LoadedDoc(title or path.stem)

    for table in soup.find_all("table"):
        rows = [[c.get_text(" ", strip=True) for c in tr.find_all(["th", "td"])] for tr in table.find_all("tr")]
        rows = [r for r in rows if any(r)]
        if len(rows) > 1:
            lines = [_row_line(rows[0], r) for r in rows[1:]]
            doc.sections.append(Section("\n".join(lines), "bảng", True))
        table.decompose()

    current, buf = "", []

    def flush() -> None:
        body = "\n".join(buf).strip()
        if body:
            doc.sections.append(Section(body, current))
        buf.clear()

    for el in (soup.body or soup).find_all(["h1", "h2", "h3", "h4", "p", "li"]):
        txt = el.get_text(" ", strip=True)
        if not txt:
            continue
        if el.name.startswith("h"):
            flush()
            current = txt
        else:
            buf.append(("- " if el.name == "li" else "") + txt)
    flush()
    return doc


# ---------- pdf ----------
def load_pdf(path: Path) -> LoadedDoc:
    from pypdf import PdfReader

    reader = PdfReader(str(path))
    doc = LoadedDoc(path.stem)
    for i, page in enumerate(reader.pages, 1):
        text = (page.extract_text() or "").strip()
        if text:
            doc.sections.append(Section(text, f"trang {i}"))
    if not doc.sections:
        raise ValueError("PDF không có lớp chữ (có thể là bản scan) — cần OCR trước khi nạp")
    return doc


# ---------- docx ----------
def load_docx(path: Path) -> LoadedDoc:
    from docx import Document
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    d = Document(str(path))
    doc = LoadedDoc(path.stem)
    stack: list[tuple[int, str]] = []
    buf: list[str] = []
    table_mode = {"on": False}

    def loc() -> str:
        return " > ".join(h for _, h in stack)

    def flush() -> None:
        body = "\n".join(buf).strip()
        if body:
            doc.sections.append(Section(body, loc(), table_mode["on"]))
        buf.clear()
        table_mode["on"] = False

    for child in d.element.body.iterchildren():
        tag = child.tag.rsplit("}", 1)[-1]
        if tag == "p":
            p = Paragraph(child, d)
            text = p.text.strip()
            if not text:
                continue
            style = (p.style.name or "") if p.style is not None else ""
            m = re.match(r"(?:Heading|Tiêu đề)\s*(\d)", style)
            if style == "Title" and doc.title == path.stem:
                doc.title = text
            elif m:
                flush()
                level = int(m.group(1))
                while stack and stack[-1][0] >= level:
                    stack.pop()
                stack.append((level, text))
            else:
                buf.append(text)
        elif tag == "tbl":
            t = Table(child, d)
            rows = [[c.text.strip() for c in r.cells] for r in t.rows]
            rows = [r for r in rows if any(r)]
            if len(rows) > 1:
                flush()
                buf.extend(_row_line(rows[0], r) for r in rows[1:])
                table_mode["on"] = True
                flush()
    flush()
    return doc


# ---------- xlsx ----------
def load_xlsx(path: Path) -> LoadedDoc:
    from openpyxl import load_workbook

    wb = load_workbook(str(path), read_only=True, data_only=True)
    doc = LoadedDoc(path.stem)
    for ws in wb.worksheets:
        rows = [["" if c is None else str(c).strip() for c in r] for r in ws.iter_rows(values_only=True)]
        rows = [r for r in rows if any(r)]
        if len(rows) < 2:
            if rows:
                doc.sections.append(Section(" | ".join(c for c in rows[0] if c), f"sheet {ws.title}", True))
            continue
        headers = rows[0]
        lines = [_row_line(headers, r) for r in rows[1:]]
        doc.sections.append(Section("\n".join(l for l in lines if l), f"sheet {ws.title}", True))
    wb.close()
    return doc


# ---------- pptx ----------
def load_pptx(path: Path) -> LoadedDoc:
    from pptx import Presentation

    prs = Presentation(str(path))
    doc = LoadedDoc(path.stem)
    for i, slide in enumerate(prs.slides, 1):
        parts: list[str] = []
        for shape in slide.shapes:
            if shape.has_text_frame:
                t = "\n".join(p.text.strip() for p in shape.text_frame.paragraphs if p.text.strip())
                if t:
                    parts.append(t)
            if getattr(shape, "has_table", False) and shape.has_table:
                rows = [[c.text.strip() for c in r.cells] for r in shape.table.rows]
                if len(rows) > 1:
                    parts.extend(_row_line(rows[0], r) for r in rows[1:])
        if slide.has_notes_slide and slide.notes_slide.notes_text_frame is not None:
            note = slide.notes_slide.notes_text_frame.text.strip()
            if note:
                parts.append(f"Ghi chú: {note}")
        if parts:
            doc.sections.append(Section("\n".join(parts), f"slide {i}"))
    return doc


LOADERS: dict[str, Callable[[Path], LoadedDoc]] = {
    ".txt": load_text, ".log": load_text,
    ".md": load_markdown, ".markdown": load_markdown,
    ".csv": load_csv, ".tsv": load_csv,
    ".json": load_json,
    ".html": load_html, ".htm": load_html,
    ".pdf": load_pdf,
    ".docx": load_docx,
    ".xlsx": load_xlsx, ".xlsm": load_xlsx,
    ".pptx": load_pptx,
    
}
SUPPORTED = set(LOADERS)


def load_file(path: Path) -> LoadedDoc:
    loader = LOADERS.get(path.suffix.lower())
    if loader is None:
        raise ValueError(f"Định dạng chưa hỗ trợ: {path.suffix}")
    return loader(path)
