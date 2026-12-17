"""Client Ollama tối giản (chỉ dùng thư viện chuẩn). Ollama chạy local, không gửi dữ liệu ra ngoài."""
from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Iterator


class LLMUnavailable(RuntimeError):
    pass


class OllamaClient:
    def __init__(self, base_url: str, model: str, timeout: int = 300) -> None:
        self.base, self.model, self.timeout = base_url.rstrip("/"), model, timeout

    def _post(self, path: str, payload: dict):
        req = urllib.request.Request(
            self.base + path, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}
        )
        try:
            return urllib.request.urlopen(req, timeout=self.timeout)
        except (urllib.error.URLError, ConnectionError, TimeoutError) as e:
            raise LLMUnavailable(f"Không kết nối được Ollama tại {self.base} ({e}). Hãy chạy `ollama serve` và `ollama pull {self.model}`.") from e

    def is_up(self) -> bool:
        try:
            urllib.request.urlopen(self.base + "/api/tags", timeout=2).read()
            return True
        except Exception:
            return False

    def stream(self, messages: list[dict], temperature: float = 0.1) -> Iterator[str]:
        payload = {"model": self.model, "messages": messages, "stream": True,
                   "options": {"temperature": temperature, "num_ctx": 4096}}
        with self._post("/api/chat", payload) as resp:
            for line in resp:
                if not line.strip():
                    continue
                data = json.loads(line)
                if data.get("error"):
                    raise LLMUnavailable(data["error"])
                piece = data.get("message", {}).get("content", "")
                if piece:
                    yield piece
                if data.get("done"):
                    break

    def chat(self, messages: list[dict], temperature: float = 0.1) -> str:
        return "".join(self.stream(messages, temperature))
