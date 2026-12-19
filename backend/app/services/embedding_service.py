"""Embedding service: local Ollama embeddings (POST /api/embed, with a
fallback to the older POST /api/embeddings), cached in SQLite.

The embedding model is auto-detected from installed Ollama models (see
ollama_service). If Ollama is unreachable or no embedding model is
installed, a clearly-labelled lexical (token-frequency) fallback vector
is used so the pipeline still runs; those scores are lexical, not
semantic, and are labelled as such everywhere they appear.
"""
import hashlib
import json
import math
import re

import httpx

from app import config
from app.database.db import get_session
from app.database.models import EmbeddingCache
from app.services import ollama_service
from app.services.llm_service import LLMUnavailable

FALLBACK_DIM = 512
FALLBACK_MODEL = "lexical-fallback-no-embedding-model"


def embedding_configured() -> bool:
    """True when Ollama is reachable and an embedding model was resolved."""
    return ollama_service.active_embed_model() is not None


def active_model() -> str:
    return ollama_service.active_embed_model() or FALLBACK_MODEL


def _lexical_vector(text: str):
    vec = [0.0] * FALLBACK_DIM
    for tok in re.findall(r"[a-z0-9]+", text.lower()):
        idx = int(hashlib.md5(tok.encode()).hexdigest(), 16) % FALLBACK_DIM
        vec[idx] += 1.0
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]


def _normalize(vec):
    norm = math.sqrt(sum(v * v for v in vec)) or 1.0
    return [v / norm for v in vec]  # normalized: inner product = cosine


def _ollama_embed(model: str, texts):
    """Embed via /api/embed (batch); fall back to /api/embeddings (single)."""
    try:
        r = httpx.post(f"{config.OLLAMA_BASE_URL}/api/embed",
                       json={"model": model, "input": texts},
                       timeout=config.OLLAMA_EMBED_TIMEOUT)
        if r.status_code == 404:
            raise _LegacyEndpoint()
        r.raise_for_status()
        embeddings = r.json().get("embeddings") or []
        if len(embeddings) != len(texts) or not embeddings or not embeddings[0]:
            raise LLMUnavailable(f"Ollama /api/embed returned no vectors for '{model}'.")
        return [_normalize(list(v)) for v in embeddings]
    except _LegacyEndpoint:
        out = []
        for t in texts:
            r = httpx.post(f"{config.OLLAMA_BASE_URL}/api/embeddings",
                           json={"model": model, "prompt": t},
                           timeout=config.OLLAMA_EMBED_TIMEOUT)
            r.raise_for_status()
            vec = r.json().get("embedding") or []
            if not vec:
                raise LLMUnavailable(
                    f"Ollama /api/embeddings returned no vector for '{model}'.")
            out.append(_normalize(list(vec)))
        return out
    except httpx.HTTPError as e:
        raise LLMUnavailable(
            f"Ollama embedding request failed ({model}): {e}. "
            "Is Ollama running? Try `ollama serve`.") from e


class _LegacyEndpoint(Exception):
    pass


def embed_texts(texts):
    """Return (vectors, model_name). Uses cache; batch-embeds cache misses.

    Cache rows are keyed by model name, so switching embedding models
    never mixes incompatible vectors. If the Ollama call fails, the
    labelled lexical fallback is used for the whole batch (never a mix).
    """
    model = active_model()
    vectors = [None] * len(texts)
    misses = []
    with get_session() as s:
        for i, t in enumerate(texts):
            key = hashlib.sha256(f"{model}\n{t}".encode()).hexdigest()
            row = s.get(EmbeddingCache, key)
            if row and row.model == model:
                vectors[i] = json.loads(row.vector_json)
            else:
                misses.append((i, t, key))
    if misses:
        fresh = None
        if model != FALLBACK_MODEL:
            try:
                fresh = _ollama_embed(model, [t for _, t, _ in misses])
            except Exception:  # noqa: BLE001 - fall through to lexical, labelled
                fresh = None
                model = FALLBACK_MODEL
                # Cached vectors from the real model must not mix with
                # lexical ones: recompute everything lexically.
                vectors = [_lexical_vector(t) for t in texts]
                misses = []
        if misses:
            if fresh is None:
                fresh = [_lexical_vector(t) for _, t, _ in misses]
            with get_session() as s:
                for (i, _t, key), vec in zip(misses, fresh):
                    vectors[i] = vec
                    s.merge(EmbeddingCache(cache_key=key, model=model,
                                           dimension=len(vec),
                                           vector_json=json.dumps(vec)))
                s.commit()
    return vectors, model
