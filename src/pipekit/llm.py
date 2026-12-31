"""LLM backends: a deterministic mock and an OpenAI-compatible HTTP client."""
from __future__ import annotations

import json
import os
import urllib.request
from typing import Protocol


# Any backend must match this
class LLMBackend(Protocol):
    def complete(self, system: str, prompt: str, temperature: float) -> str: ...


# Offline fake model
class MockLLM:
    """Offline backend for tests and demos."""

    def complete(self, system: str, prompt: str, temperature: float) -> str:
        return f"[mock] {prompt}"


# Real OpenAI-style client
class OpenAICompatLLM:
    def __init__(self, api_base: str | None = None, api_key: str | None = None,
                 model: str | None = None) -> None:
        self.api_base = (api_base or os.environ.get(
            "PIPEKIT_API_BASE", "https://api.openai.com/v1")).rstrip("/")
        self.api_key = api_key or os.environ.get("PIPEKIT_API_KEY", "")
        self.model = model or os.environ.get("PIPEKIT_MODEL", "gpt-4o-mini")

    # Send chat request, return reply
    def complete(self, system: str, prompt: str, temperature: float) -> str:
        body = json.dumps({
            "model": self.model,
            "temperature": temperature,
            "messages": [
                {"role": "system", "content": system},
                {"role": "user", "content": prompt},
            ],
        }).encode()
        req = urllib.request.Request(
            f"{self.api_base}/chat/completions", data=body,
            headers={"Content-Type": "application/json",
                     "Authorization": f"Bearer {self.api_key}"})
        with urllib.request.urlopen(req, timeout=60) as resp:
            data = json.loads(resp.read())
        return data["choices"][0]["message"]["content"]
