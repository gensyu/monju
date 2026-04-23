from __future__ import annotations

from dataclasses import dataclass

import httpx


@dataclass
class OllamaClient:
    base_url: str
    model: str

    def chat(self, *, system: str, user: str, timeout_s: float = 120.0) -> str:
        """
        POST /api/chat (stream=false) を使って 1 回の要約を生成する。
        """
        url = f"{self.base_url.rstrip('/')}/api/chat"
        payload = {
            "model": self.model,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": user},
            ],
            "stream": False,
        }
        with httpx.Client(timeout=timeout_s) as client:
            r = client.post(url, json=payload)
            r.raise_for_status()
            data = r.json()
        msg = (data.get("message") or {}).get("content") or ""
        return str(msg)
