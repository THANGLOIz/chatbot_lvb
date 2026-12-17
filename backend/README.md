# LVB RAG Chatbot — Backend (chạy local)

Backend Python/FastAPI cho chatbot nội bộ LVB: đọc tài liệu nhiều định dạng → cắt chunk → tìm kiếm lai (BM25 + vector) → LLM chạy local (Ollama) → trả lời có trích nguồn, **có phân quyền theo thư mục**. Không Docker, không gọi dịch vụ đám mây.

## Cấu trúc
```
app/
  main.py                FastAPI: /auth/login, /chat, /chat/stream, /debug/search, /admin/ingest, /health
  config.py              cấu hình + ROLE_ACCESS (role nào đọc thư mục nào)
  auth.py                đăng nhập (PBKDF2 + token HMAC), thay bằng SSO/LDAP khi lên server
  ingestion/             loaders.py (pdf, docx, xlsx, pptx, csv, json, html, md, txt) · chunker.py · pipeline.py
  retrieval/             text.py (Lào/Việt/Anh) · bm25.py · embedder.py · vector_store.py (Chroma) · retriever.py (RRF)
  llm/ollama.py          gọi Ollama local, có streaming
  rag/                   prompt.py · service.py
data/                    public/ internal/ hr/ customers/   ← tên thư mục = mức truy cập
scripts/                 make_sample_data · ingest · eval_retrieval · create_user
tests/                   unit test + bộ câu hỏi kiểm tra (eval_questions.json)
```

## Cài đặt (Windows, PowerShell)
```powershell
cd lvb-rag-backend
python -m venv .venv ; .venv\Scripts\activate
pip install -r requirements.txt          # nếu có GPU NVIDIA: cài torch bản CUDA trước (pytorch.org)
copy .env.example .env                   # đổi SECRET_KEY
```

## Bước 1 — Test RETRIEVAL trước (chưa cần LLM, chưa cần tải model)
```powershell
python -m scripts.make_sample_data       # tạo dữ liệu mẫu + 4 tài khoản demo
# trong .env đặt RETRIEVAL_MODE=lexical để thử nhanh
python -m scripts.ingest
python -m scripts.eval_retrieval         # kỳ vọng 19/19 PASS (gồm cả kiểm tra không rò rỉ dữ liệu)
python -m unittest discover -s tests -t .
```
## Bước 2 — Bật vector (hybrid)
Đặt `RETRIEVAL_MODE=hybrid`, chạy `python -m scripts.ingest` (lần đầu tải BAAI/bge-m3 ~2.2GB), rồi `python -m scripts.eval_retrieval` lại và so sánh.

## Bước 3 — Bật LLM
```powershell
ollama pull qwen2.5:7b-instruct          # nếu VRAM 6GB chật: qwen2.5:3b-instruct
uvicorn app.main:app --reload --port 8000
```
Mở http://127.0.0.1:8000/docs để thử. Tài khoản demo: `nhanvien/nhanvien123`, `cskh/cskh123`, `nhansu/nhansu123`, `admin/admin123` (**đổi khi dùng thật**: `python -m scripts.create_user`).

## Bước 4 — Nối frontend
Gọi `POST /auth/login` → lấy `token` → gửi `Authorization: Bearer <token>`.
- `POST /chat` → `{answer, language, sources[]}`
- `POST /chat/stream` → SSE: `{"type":"token"}` … `{"type":"sources"}` … `{"type":"done"}`
CORS mặc định cho `localhost:3000` và `localhost:5173` (đổi trong `.env`).

## Thêm dữ liệu thật
Chép file vào `data/<mức truy cập>/` rồi `python -m scripts.ingest` (nạp tăng dần theo hash file; file xoá/sửa tự cập nhật). Thư mục lạ (vd. `data/legal/`) chỉ admin thấy cho đến khi thêm vào `ROLE_ACCESS`.

## Lưu ý / giới hạn
- Dữ liệu trong `data/` là **mẫu hư cấu** (tên người, số liệu, lãi suất, phí). Không dùng làm thông tin thật.
- PDF scan (ảnh) cần OCR riêng; hiện loader báo lỗi rõ ràng cho file đó.
- Chất lượng trả lời tiếng Lào phụ thuộc LLM: model nhỏ chạy local thường yếu tiếng Lào hơn Việt/Anh. Truy xuất tiếng Lào dùng n-gram ký tự nên vẫn tìm đúng đoạn; hãy test câu trả lời Lào với nhiều model.
- Phân quyền hiện lọc ở tầng truy xuất (chunk không được phép sẽ không bao giờ vào prompt) — đúng chỗ cần chặn.
