"""Ollama local-model service: discovery + auto-detection.

The app does not assume which models are installed on this laptop. On first
use (and whenever /api/health is checked) it calls GET /api/tags, then:

- Chat model: the configured OLLAMA_CHAT_MODEL (default qwen2.5:3b, the
  model installed on the target laptop) if installed, else a sensible
  installed chat model (qwen2.5 / llama3.1 / mistral / ...).
  Embedding-only models are never picked for chat.
- Embed model: the configured OLLAMA_EMBED_MODEL (default
  nomic-embed-text:latest, already installed) if installed, else an
  installed embedding model (nomic-embed-text / mxbai-embed-large /
  all-minilm / bge-...). Chat models are never picked for embeddings.

If Ollama is unreachable or no suitable model exists, resolution returns
None for that role and callers use the labelled fallbacks (extractive
summaries, heuristic gaps, rule-based recommendations, lexical similarity).
Nothing here crashes the app and nothing fakes LLM output.
"""
import logging
import threading
import time

import httpx

from app import config

log = logging.getLogger("projectdna.ollama")

# Name fragments that mark an embedding-only model.
_EMBED_HINTS = ("embed", "nomic", "mxbai", "all-minilm", "minilm", "bge",
                "e5-", "snowflake-arctic", "granite-embedding")
# Preferred chat families, best first, when the configured model is missing.
_CHAT_PREFERENCE = ("qwen2.5:3b", "qwen2.5", "qwen3", "qwen",
                    "llama3.1", "llama3.2", "llama3",
                    "mistral", "gemma3", "gemma2", "gemma", "phi4",
                    "phi3", "phi", "deepseek", "command-r", "vicuna",
                    "llama2", "llama")
# Preferred embedding families, best first.
_EMBED_PREFERENCE = ("nomic-embed-text:latest", "nomic-embed-text",
                     "mxbai-embed-large", "all-minilm",
                     "bge-m3", "bge", "snowflake-arctic-embed",
                     "granite-embedding", "nomic", "mxbai", "minilm", "embed")

_CACHE_TTL = 30.0  # seconds; /api/health forces a refresh
_lock = threading.Lock()
_cache = {"at": 0.0, "status": None}


def is_embedding_model(name: str) -> bool:
    n = (name or "").lower()
    return any(h in n for h in _EMBED_HINTS)


def _base(name: str) -> str:
    return (name or "").split(":")[0].lower()


def _pick(configured, installed, preference, want_embedding):
    """Pick a model for one role, or None. Never cross chat/embed roles."""
    pool = [m for m in installed if is_embedding_model(m) == want_embedding]
    if not pool:
        return None
    if configured:
        for m in pool:  # exact match, e.g. qwen2.5:3b
            if m.lower() == configured.lower():
                return m
        for m in pool:  # same family, different tag, e.g. qwen2.5:latest
            if _base(m) == _base(configured):
                return m
    for pref in preference:
        for m in pool:
            if _base(m) == pref or m.lower().startswith(pref):
                return m
    return pool[0]


def _fetch_installed():
    """Return (reachable, [model names], error_message)."""
    try:
        r = httpx.get(f"{config.OLLAMA_BASE_URL}/api/tags",
                      timeout=config.OLLAMA_TAGS_TIMEOUT)
        r.raise_for_status()
        models = [m.get("name", "") for m in r.json().get("models", [])]
        return True, [m for m in models if m], ""
    except Exception as e:  # noqa: BLE001 - unreachable Ollama is a normal state
        return False, [], str(e)


def resolve(force_refresh: bool = False) -> dict:
    """Resolve configured vs active models. Cached briefly; thread-safe."""
    now = time.time()
    with _lock:
        if (not force_refresh and _cache["status"] is not None
                and now - _cache["at"] < _CACHE_TTL):
            return _cache["status"]
        reachable, installed, error = _fetch_installed()
        chat = _pick(config.OLLAMA_CHAT_MODEL, installed,
                     _CHAT_PREFERENCE, want_embedding=False) if reachable else None
        embed = _pick(config.OLLAMA_EMBED_MODEL, installed,
                      _EMBED_PREFERENCE, want_embedding=True) if reachable else None
        if not reachable:
            message = (f"Ollama not reachable at {config.OLLAMA_BASE_URL}. "
                       "Start Ollama (or run `ollama serve`); labelled "
                       "fallbacks are being used meanwhile.")
        elif chat is None and embed is None:
            message = ("Ollama is running but no suitable chat or embedding "
                       "model is installed. Run `ollama pull qwen2.5:3b` "
                       "and `ollama pull nomic-embed-text`.")
        elif chat is None:
            message = ("No chat model installed; using fallback text "
                       "generation. Run `ollama pull qwen2.5:3b` "
                       "(or set OLLAMA_CHAT_MODEL in backend/.env).")
        elif embed is None:
            message = ("No embedding model installed; using labelled "
                       "lexical similarity. Run "
                       "`ollama pull nomic-embed-text` "
                       "(or set OLLAMA_EMBED_MODEL in backend/.env).")
        else:
            message = f"Using Ollama chat model '{chat}' and embedding model '{embed}'."
        status = {
            "reachable": reachable,
            "base_url": config.OLLAMA_BASE_URL,
            "configured_chat_model": config.OLLAMA_CHAT_MODEL,
            "configured_embed_model": config.OLLAMA_EMBED_MODEL,
            "active_chat_model": chat,
            "active_embed_model": embed,
            "installed_models": installed,
            "message": message,
            "error": error or None,
        }
        prev = _cache["status"]
        _cache.update(at=now, status=status)
        if prev is None or (prev["active_chat_model"], prev["active_embed_model"],
                            prev["reachable"]) != (chat, embed, reachable):
            print(f"[ProjectDNA] {message}", flush=True)
            log.info(message)
        return status


def active_chat_model():
    return resolve()["active_chat_model"]


def active_embed_model():
    return resolve()["active_embed_model"]
