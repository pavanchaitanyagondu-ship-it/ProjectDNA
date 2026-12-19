"""Central configuration (local-only Ollama edition).

No API keys are needed for the LLM or embeddings: both run locally through
Ollama on this machine. Settings come from backend/.env (see .env.example).
The only optional key is OPENALEX_API_KEY, used only for paper retrieval.
"""
import os
from pathlib import Path
from dotenv import load_dotenv

BACKEND_DIR = Path(__file__).resolve().parent.parent
load_dotenv(BACKEND_DIR / ".env")

DATA_DIR = Path(os.getenv("DATA_DIR", BACKEND_DIR / "data"))
if not DATA_DIR.is_absolute():
    DATA_DIR = BACKEND_DIR / DATA_DIR
DATA_DIR.mkdir(parents=True, exist_ok=True)

# --- Ollama (local LLM + embeddings) ---------------------------------------
OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434").rstrip("/")
# Defaults are the exact models installed on the target laptop
# (qwen2.5:3b chat + nomic-embed-text:latest embeddings), so no model
# download is needed. If they are ever missing, the app auto-detects a
# suitable installed model from `ollama list` (GET /api/tags) as a safety
# net. See
# app/services/ollama_service.py and docs/OLLAMA_SETUP.md.
OLLAMA_CHAT_MODEL = os.getenv("OLLAMA_CHAT_MODEL", "qwen2.5:3b").strip()
OLLAMA_EMBED_MODEL = os.getenv("OLLAMA_EMBED_MODEL", "nomic-embed-text:latest").strip()
# Local generation can be slow on first load; keep generous timeouts.
OLLAMA_TIMEOUT = float(os.getenv("OLLAMA_TIMEOUT_SECONDS", "300"))
OLLAMA_EMBED_TIMEOUT = float(os.getenv("OLLAMA_EMBED_TIMEOUT_SECONDS", "120"))
OLLAMA_TAGS_TIMEOUT = float(os.getenv("OLLAMA_TAGS_TIMEOUT_SECONDS", "3"))

# --- Research retrieval (internet; papers only) ----------------------------
OPENALEX_MAILTO = os.getenv("OPENALEX_MAILTO", "").strip()
OPENALEX_API_KEY = os.getenv("OPENALEX_API_KEY", "").strip()  # optional

DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{(DATA_DIR / 'projectdna.db').as_posix()}")
REQUEST_TIMEOUT = float(os.getenv("REQUEST_TIMEOUT_SECONDS", "30"))
CACHE_TTL_HOURS = int(os.getenv("CACHE_TTL_HOURS", "24"))
VECTOR_BACKEND = os.getenv("VECTOR_BACKEND", "auto")  # auto | faiss | numpy
MAX_PAPERS = int(os.getenv("MAX_PAPERS", "15"))

# Some environments set NO_PROXY entries like "[::1]" that httpx cannot parse
# ("Invalid port"); drop bracketed entries so proxy handling keeps working.
for _var in ("NO_PROXY", "no_proxy"):
    if os.getenv(_var):
        os.environ[_var] = ",".join(
            e for e in os.environ[_var].split(",") if "[" not in e)
# Ollama is local: never route it through a proxy.
for _var in ("NO_PROXY", "no_proxy"):
    _parts = [p for p in os.environ.get(_var, "").split(",") if p.strip()]
    for _host in ("localhost", "127.0.0.1"):
        if _host not in _parts:
            _parts.append(_host)
    os.environ[_var] = ",".join(_parts)
