"""Centralized LLM service: local Ollama only (POST /api/chat).

No cloud APIs, no API keys. The chat model is auto-detected from the
models installed on this machine (see ollama_service). If Ollama is not
running or no chat model is installed, LLMUnavailable is raised and the
agents use their labelled fallbacks — LLM output is never faked.
"""
import json
import re

import httpx

from app import config
from app.services import ollama_service


class LLMUnavailable(Exception):
    pass


def llm_configured() -> bool:
    """True when Ollama is reachable and a chat model was resolved."""
    return ollama_service.active_chat_model() is not None


def active_chat_model():
    return ollama_service.active_chat_model()


def _chat(prompt: str, json_mode: bool = False) -> str:
    model = ollama_service.active_chat_model()
    if not model:
        raise LLMUnavailable(ollama_service.resolve()["message"])
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "stream": False,
        # Tuned for the small local qwen2.5:3b on CPU: low temperature
        # for stable JSON, enough context for retrieved-paper prompts
        # without excessive RAM, and room for a full structured answer.
        # Timeout is config.OLLAMA_TIMEOUT (default 300s, generous for
        # first-call model loading on a laptop).
        "options": {"temperature": 0.2, "num_ctx": 8192,
                    "num_predict": 2048},
    }
    if json_mode:
        payload["format"] = "json"
    try:
        r = httpx.post(f"{config.OLLAMA_BASE_URL}/api/chat", json=payload,
                       timeout=config.OLLAMA_TIMEOUT)
        r.raise_for_status()
    except httpx.HTTPError as e:
        raise LLMUnavailable(
            f"Ollama chat request failed ({model}): {e}. "
            "Is Ollama running? Try `ollama serve`.") from e
    data = r.json()
    text = (data.get("message") or {}).get("content") or ""
    if not text.strip():
        raise LLMUnavailable(f"Ollama model '{model}' returned an empty response.")
    return text


def generate_text(prompt: str) -> str:
    return _chat(prompt, json_mode=False)


def _parse_json(text: str):
    text = re.sub(r"^```(?:json)?|```$", "", text.strip(), flags=re.M).strip()
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        m = re.search(r"(\[.*\]|\{.*\})", text, re.S)
        if m:
            return json.loads(m.group(1))
        raise LLMUnavailable("Local LLM returned unparseable JSON")


def generate_json(prompt: str):
    """Generate and parse JSON (object or array) via Ollama format=json,
    with a tolerant parsing fallback. Raises LLMUnavailable on failure."""
    wants_array = "JSON array" in prompt
    text = _chat(prompt + "\nRespond with valid JSON only, no markdown fences.",
                 json_mode=True)
    out = _parse_json(text)
    if wants_array and isinstance(out, dict):
        # Local models in JSON mode sometimes wrap the array in an object,
        # e.g. {"queries": [...]} or {"items": [...]}. Unwrap a lone list.
        lists = [v for v in out.values() if isinstance(v, list)]
        if len(lists) == 1:
            return lists[0]
        if lists:
            return lists[0]
    return out
