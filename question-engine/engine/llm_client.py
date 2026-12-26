"""Stdlib-only LLM client for the Bhajjoray Azure container (and compatible APIs)."""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

from .config import LLMConfig


class LLMError(RuntimeError):
    """Raised when the LLM endpoint fails after retries."""


class LLMClient:
    """Supports OpenAI-compatible chat completions, Ollama /api/chat, and Azure OpenAI."""

    def __init__(self, config: LLMConfig) -> None:
        self.config = config

    def _endpoint_candidates(self) -> List[str]:
        base = self.config.base_url.rstrip("/")
        if self.config.api_type == "ollama":
            if base.endswith("/api/chat"):
                return [base]
            return [f"{base}/api/chat"]
        if self.config.api_type == "azure_openai":
            if "/chat/completions" in base:
                return [base]
            return [
                f"{base}/openai/deployments/{self.config.model}/chat/completions"
                f"?api-version={self.config.api_version}"
            ]
        # Default: openai_compat (vLLM, llama.cpp, LiteLLM, Azure Container Apps OpenAI proxy)
        if base.endswith("/chat/completions"):
            return [base]
        if base.endswith("/v1"):
            return [f"{base}/chat/completions"]
        return [f"{base}/v1/chat/completions", f"{base}/chat/completions"]

    def _headers(self) -> Dict[str, str]:
        headers = {"Content-Type": "application/json", "Accept": "application/json"}
        if self.config.api_key:
            if self.config.api_type == "azure_openai":
                headers["api-key"] = self.config.api_key
            else:
                headers["Authorization"] = f"Bearer {self.config.api_key}"
        headers.update(self.config.custom_headers)
        return headers

    def _build_payload(
        self,
        messages: List[Dict[str, str]],
        temperature: Optional[float],
        max_tokens: Optional[int],
    ) -> Dict[str, Any]:
        temp = self.config.temperature if temperature is None else temperature
        toks = self.config.max_tokens if max_tokens is None else max_tokens
        if self.config.api_type == "ollama":
            return {
                "model": self.config.model,
                "messages": messages,
                "stream": False,
                "options": {"temperature": temp, "num_predict": toks},
            }
        payload: Dict[str, Any] = {
            "messages": messages,
            "temperature": temp,
            "max_tokens": toks,
        }
        if self.config.api_type != "azure_openai":
            payload["model"] = self.config.model
        return payload

    def _extract_content(self, data: Dict[str, Any]) -> str:
        # OpenAI-compatible / Azure OpenAI response
        choices = data.get("choices")
        if isinstance(choices, list) and choices:
            msg = choices[0].get("message") or {}
            content = msg.get("content")
            if isinstance(content, str):
                return content
            if isinstance(content, list):
                return "".join(
                    part.get("text", "") for part in content if isinstance(part, dict)
                )
        # Ollama response
        msg = data.get("message")
        if isinstance(msg, dict) and isinstance(msg.get("content"), str):
            return msg["content"]
        # Fallback text field
        if isinstance(data.get("response"), str):
            return data["response"]
        raise LLMError(f"Unrecognized LLM response payload keys: {list(data.keys())}")

    def chat(
        self,
        messages: List[Dict[str, str]],
        *,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        retries: int = 3,
    ) -> str:
        if not self.config.is_configured:
            raise LLMError("BHAJJORAY_LLM_BASE_URL is not configured")

        payload_bytes = json.dumps(
            self._build_payload(messages, temperature, max_tokens)
        ).encode("utf-8")
        headers = self._headers()
        last_error: Optional[Exception] = None

        for url in self._endpoint_candidates():
            for attempt in range(retries):
                req = urllib.request.Request(url, data=payload_bytes, headers=headers, method="POST")
                try:
                    with urllib.request.urlopen(req, timeout=self.config.timeout_seconds) as resp:
                        raw = resp.read().decode("utf-8", errors="replace")
                    data = json.loads(raw)
                    return self._extract_content(data)
                except urllib.error.HTTPError as exc:
                    body = ""
                    try:
                        body = exc.read().decode("utf-8", errors="replace")[:400]
                    except Exception:
                        pass
                    last_error = LLMError(f"HTTP {exc.code} from {url}: {body}")
                    if exc.code == 404:
                        # Try next endpoint candidate immediately
                        break
                    if exc.code in {429, 500, 502, 503, 504} and attempt < retries - 1:
                        time.sleep(2 ** attempt)
                        continue
                    raise last_error from exc
                except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
                    last_error = LLMError(f"Request error calling {url}: {exc}")
                    if attempt < retries - 1:
                        time.sleep(2 ** attempt)
                        continue
                    break

        raise last_error or LLMError("LLM request failed with unknown error")


def extract_python_code(text: str) -> str:
    """Extract Python source from a fenced code block (or return trimmed text)."""
    fence_match = re.search(r"```(?:python|py)?\s*\n(.*?)```", text, flags=re.DOTALL | re.IGNORECASE)
    if fence_match:
        return fence_match.group(1).strip() + "\n"
    return text.strip() + "\n"


def extract_json_object(text: str) -> Dict[str, Any]:
    """Extract the first JSON object from an LLM reply."""
    fence_match = re.search(r"```(?:json)?\s*\n(\{.*?\})\s*```", text, flags=re.DOTALL | re.IGNORECASE)
    raw = fence_match.group(1) if fence_match else text
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1 or end <= start:
        raise ValueError("No JSON object found in LLM response")
    parsed = json.loads(raw[start : end + 1])
    if not isinstance(parsed, dict):
        raise ValueError("Parsed JSON payload is not an object")
    return parsed
