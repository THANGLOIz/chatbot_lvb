@echo off
rem Chạy backend (cổng 8000) và frontend (cổng 3000) trong 2 cửa sổ. Cần: đã cài venv + npm install (xem README.md)
start "LVB backend" cmd /k "cd /d %~dp0backend && call .venv\Scripts\activate && uvicorn app.main:app --port 8010"
start "LVB frontend" cmd /k "cd /d %~dp0frontend && npm run dev"
echo Mo trinh duyet: http://localhost:3001
