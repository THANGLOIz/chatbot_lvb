# LVB RAG Chatbot — Backend + Frontend (chạy nội bộ)

```
lvb-chatbot/
  backend/    FastAPI + RAG (ChromaDB, BM25, Ollama) — xem backend/README.md
  frontend/   Next.js 14 (App Router) — giao diện LVB đã thiết kế, nối API thật
  start-dev.bat   mở cả 2 trên Windows
```

## Chạy lần đầu (Windows)
**Backend** (cổng 8000)
```powershell
cd backend
python -m venv .venv ; .venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env                 # đổi SECRET_KEY
python -m scripts.make_sample_data     # dữ liệu mẫu + 4 tài khoản demo
python -m scripts.ingest               # (RETRIEVAL_MODE=lexical để thử nhanh, hybrid khi đã tải bge-m3)
ollama pull qwen2.5:7b-instruct        # hoặc 3b-instruct nếu VRAM 6GB chật
```
**Frontend** (cổng 3000; cần Node.js 18.18+ / 20+)
```powershell
cd frontend
copy .env.local.example .env.local
npm install
```
Sau đó chạy `start-dev.bat` (hoặc `uvicorn app.main:app --port 8000` ở backend và `npm run dev` ở frontend), mở http://localhost:3000.
Đăng nhập thử: `nhanvien/nhanvien123`, `cskh/cskh123`, `nhansu/nhansu123`, `admin/admin123`.

## So với bản demo UI
Giữ nguyên bố cục, màu `#184BA6`, logo, 3 ngôn ngữ (VI/ລາວ/EN), sáng/tối, lịch sử, trích nguồn. Thay phần giả lập bằng dữ liệu thật:
| Demo | Bản này |
|---|---|
| Đăng nhập giả | `POST /auth/login`, token Bearer, hết hạn thì tự về màn đăng nhập |
| Câu trả lời mẫu theo regex | `POST /chat/stream` (SSE) — trả lời từng chữ, có nút **Dừng** |
| Nguồn + "độ khớp %" | Nguồn thật (file, vị trí, đoạn trích). Không hiện % vì điểm RRF không phải phần trăm; thay bằng nhãn Từ khóa/Ngữ nghĩa |
| Hồ sơ NV giả (mã NV, phòng ban…) | Tên, tài khoản, vai trò, quyền truy cập thật từ backend |
| Phạm vi tìm kiếm cố định | Lấy theo quyền của người dùng (`/auth/me`), backend chỉ cho THU HẸP, không mở rộng quyền |
| 👍/👎 chỉ đổi màu | Ghi vào `backend/storage/feedback.jsonl` (`POST /feedback`) |
| Badge "Bản demo" | Trạng thái AI: sẵn sàng / Ollama chưa chạy / mất kết nối backend |

Chỉ số `[1]`, `[2]` trong câu trả lời bấm được để mở đoạn nguồn tương ứng.

## Lên server nội bộ
1. `frontend/.env.local`: `NEXT_PUBLIC_API_URL=http://<IP-server>:8000` (biến này được "đóng" vào bản build → sửa xong phải `npm run build` lại).
2. `backend/.env`: thêm `http://<IP-server>:3000` vào `CORS_ORIGINS`, đổi `SECRET_KEY`, đổi mật khẩu tài khoản demo (`python -m scripts.create_user`).
3. Chạy `npm run build` rồi `npm run start:lan`; backend `uvicorn app.main:app --host 0.0.0.0 --port 8000`.
4. Server không có internet: chạy `npm install` + `npm run build` ở máy có mạng rồi chép cả thư mục (gồm `node_modules`, `.next`) sang. Không dùng font/CDN ngoài nên giao diện không cần internet.
5. Dùng http trên mạng nội bộ thì token đi không mã hoá — nên đặt sau reverse proxy HTTPS (nginx/Caddy) hoặc SSO của ngân hàng trước khi dùng thật.

## Lưu ý
- Lịch sử chat lưu ở `sessionStorage` của trình duyệt (mất khi đóng tab, và bị xoá khi đăng xuất) — chủ ý để máy dùng chung không lộ nội dung hỏi đáp. Muốn lưu lâu dài cần làm lịch sử phía server.
- Chuỗi tiếng Lào cần người bản ngữ rà soát. Font dùng Inter → Segoe UI → Leelawadee UI (Windows có sẵn chữ Lào); có thể thêm file font vào `frontend/public` nếu muốn đồng nhất.
- Mật khẩu/tài khoản demo chỉ để thử.
