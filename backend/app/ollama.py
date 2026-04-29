import json
import httpx
from typing import AsyncIterator
from app.config import settings


class OllamaClient:
    """Thin async wrapper around the Ollama REST API."""

    def __init__(self):
        self.base_url = settings.ollama_base_url
        self.model    = settings.ollama_model
        self.timeout  = settings.ollama_timeout

    # ── Health ─────────────────────────────────────────────────────────────────

    async def is_reachable(self) -> bool:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                r = await client.get(f"{self.base_url}/api/tags")
                if r.status_code != 200:
                    return False
                data = r.json()
                available = [m["name"] for m in data.get("models", [])]
                return any(self.model.split(":")[0] in name for name in available)
        except Exception:
            return False

    async def list_models(self) -> list[str]:
        try:
            async with httpx.AsyncClient(timeout=5) as client:
                r = await client.get(f"{self.base_url}/api/tags")
                r.raise_for_status()
                return [m["name"] for m in r.json().get("models", [])]
        except Exception:
            return []

    # ── Non-streaming generate ──────────────────────────────────────────────────

    async def generate(self, prompt: str, system: str = "") -> tuple[str, int]:
        """
        Call Ollama generate (non-streaming).
        num_predict=2048 ensures Gemma-4-E2B has enough tokens to complete
        the full JSON without truncating mid-object.
        """
        payload = {
            "model":  self.model,
            "prompt": prompt,
            "system": system,
            "stream": False,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "top_k": 40,
                "num_predict": 2048,   # max output tokens — enough for full JSON
                "num_ctx": 4096,       # context window for prompt + output
            },
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            r = await client.post(f"{self.base_url}/api/generate", json=payload)
            r.raise_for_status()
            data = r.json()
            return data.get("response", ""), data.get("eval_count", 0)

    # ── Streaming generate ──────────────────────────────────────────────────────

    async def stream_generate(
        self, prompt: str, system: str = ""
    ) -> AsyncIterator[str]:
        """
        Yield response tokens one chunk at a time.
        num_predict=2048 prevents mid-JSON truncation during streaming.
        """
        payload = {
            "model":  self.model,
            "prompt": prompt,
            "system": system,
            "stream": True,
            "options": {
                "temperature": 0.7,
                "top_p": 0.9,
                "top_k": 40,
                "num_predict": 2048,   # must match non-streaming value
                "num_ctx": 4096,
            },
        }
        async with httpx.AsyncClient(timeout=self.timeout) as client:
            async with client.stream(
                "POST", f"{self.base_url}/api/generate", json=payload
            ) as response:
                response.raise_for_status()
                async for line in response.aiter_lines():
                    if not line.strip():
                        continue
                    try:
                        chunk = json.loads(line)
                        token = chunk.get("response", "")
                        if token:
                            yield token
                        if chunk.get("done"):
                            break
                    except json.JSONDecodeError:
                        continue


# Singleton
ollama = OllamaClient()