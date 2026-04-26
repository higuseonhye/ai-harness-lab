"""LLM adapter: mock (default), local Ollama, or Google Gemini (REST)."""

from __future__ import annotations

import json
import os
import random
import string
import urllib.error
import urllib.request
from typing import Any, Dict, Protocol
from urllib.parse import quote


def get_model(name: str) -> "ModelBackend":
    """Build a model client from `AI_HARNESS_BACKEND` (default: mock)."""
    backend = (os.environ.get("AI_HARNESS_BACKEND") or "mock").strip().lower()
    if backend == "ollama":
        return OllamaModel(name)
    if backend == "gemini":
        return GeminiModel(name)
    if backend == "mock":
        return MockModel(name)
    raise ValueError(
        f"Unknown AI_HARNESS_BACKEND={backend!r}; use mock, ollama, or gemini"
    )


class ModelBackend(Protocol):
    name: str

    def generate(self, prompt: str) -> str: ...


class MockModel:
    def __init__(self, name: str) -> None:
        self.name = name
        self._rng = random.Random(hash(name) & 0xFFFFFFFF)

    def generate(self, prompt: str) -> str:
        """Return a mock completion influenced by model name and prompt."""
        suffix = "".join(
            self._rng.choices(string.ascii_lowercase + string.digits, k=8)
        )
        return (
            f"[{self.name}] Mock response to {prompt!r} "
            f"(token-ish suffix: {suffix})"
        )


def _http_post_json(url: str, body: Dict[str, Any], headers: Dict[str, str] | None = None) -> Dict[str, Any]:
    data = json.dumps(body).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")
    req.add_header("Content-Type", "application/json")
    for k, v in (headers or {}).items():
        req.add_header(k, v)
    try:
        with urllib.request.urlopen(req, timeout=120) as resp:
            raw = resp.read().decode("utf-8")
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {e.code} from {url}: {detail}") from e
    except urllib.error.URLError as e:
        raise RuntimeError(f"Request failed: {e.reason}") from e
    return json.loads(raw)


class OllamaModel:
    """Open-source models via local Ollama (no cloud API key). $0 for inference."""

    def __init__(self, name: str) -> None:
        self.name = name
        base = (os.environ.get("OLLAMA_BASE_URL") or "http://127.0.0.1:11434").rstrip(
            "/"
        )
        self._url = f"{base}/api/chat"

    def generate(self, prompt: str) -> str:
        payload = {
            "model": self.name,
            "messages": [{"role": "user", "content": prompt}],
            "stream": False,
        }
        out = _http_post_json(self._url, payload)
        msg = out.get("message") or {}
        text = msg.get("content")
        if not text:
            raise RuntimeError(f"Unexpected Ollama response: {out!r}")
        return str(text).strip()


class GeminiModel:
    """Google Generative Language API; free tier subject to Google policy."""

    def __init__(self, name: str) -> None:
        self.name = name
        key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
        if not key:
            raise RuntimeError(
                "Set GEMINI_API_KEY (or GOOGLE_API_KEY) for AI_HARNESS_BACKEND=gemini. "
                "Get a key at https://aistudio.google.com"
            )
        self._key = key

    def generate(self, prompt: str) -> str:
        model_id = self.name
        # v1beta/models/{model}:generateContent
        base = "https://generativelanguage.googleapis.com/v1beta"
        path = f"models/{model_id}:generateContent"
        url = f"{base}/{path}?key={quote(self._key, safe='')}"
        body: Dict[str, Any] = {
            "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        }
        out = _http_post_json(url, body)
        try:
            parts = out["candidates"][0]["content"]["parts"]
            text = "".join(p.get("text", "") for p in parts)
        except (KeyError, IndexError) as e:
            raise RuntimeError(f"Unexpected Gemini response: {out!r}") from e
        if not text.strip():
            raise RuntimeError(f"Empty Gemini text: {out!r}")
        return text.strip()


# Callers can `from model import Model` (same as get_model)
Model = get_model
