"""Model access. Providers record everything needed to describe the run; secrets come from the environment only."""
from __future__ import annotations

import json
import os
import urllib.request
from dataclasses import dataclass, field


@dataclass
class Completion:
    text: str
    meta: dict = field(default_factory=dict)


def _post(url: str, headers: dict, payload: dict, timeout: int = 300) -> tuple[int, dict]:
    req = urllib.request.Request(url, data=json.dumps(payload).encode(), headers={"Content-Type": "application/json", **headers})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, json.load(r)


def anthropic_complete(model: str, prompt: str, temperature: float | None, max_tokens: int = 4096) -> Completion:
    key = os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        raise SystemExit("ANTHROPIC_API_KEY is not set")
    payload = {"model": model, "max_tokens": max_tokens, "messages": [{"role": "user", "content": prompt}]}
    if temperature is not None:
        payload["temperature"] = temperature
    status, data = _post("https://api.anthropic.com/v1/messages", {"x-api-key": key, "anthropic-version": "2023-06-01"}, payload)
    text = "".join(b.get("text", "") for b in data.get("content", []))
    return Completion(text, {"provider": "anthropic", "model_returned": data.get("model"), "id": data.get("id"), "usage": data.get("usage"), "stop_reason": data.get("stop_reason"), "http_status": status})


def openai_complete(model: str, prompt: str, temperature: float | None, max_tokens: int = 4096) -> Completion:
    key = os.environ.get("OPENAI_API_KEY")
    if not key:
        raise SystemExit("OPENAI_API_KEY is not set")
    base = os.environ.get("OPENAI_BASE_URL", "https://api.openai.com/v1")
    payload = {"model": model, "max_tokens": max_tokens, "messages": [{"role": "user", "content": prompt}]}
    if temperature is not None:
        payload["temperature"] = temperature
    status, data = _post(f"{base}/chat/completions", {"Authorization": f"Bearer {key}"}, payload)
    return Completion(data["choices"][0]["message"]["content"], {"provider": "openai-compatible", "model_returned": data.get("model"), "id": data.get("id"), "usage": data.get("usage"), "system_fingerprint": data.get("system_fingerprint"), "http_status": status})


PROVIDERS = {"anthropic": anthropic_complete, "openai": openai_complete}
