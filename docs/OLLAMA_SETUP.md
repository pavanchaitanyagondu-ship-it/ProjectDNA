# Ollama Setup — ProjectDNA (local-only edition)

**Student:** Gondu Chaitanya Pavan · M.Tech Dissertation, Mid Review 1

ProjectDNA's LLM and embeddings run **locally on your laptop** through
[Ollama](https://ollama.com). There are **no API keys, no cloud LLM, no
quotas, and nothing to host or share**. Internet is used only to retrieve
papers (OpenAlex/Crossref).

## 1. Install and start Ollama

1. Download Ollama for Windows: https://ollama.com/download and install it.
2. Ollama normally starts automatically and sits in the system tray. If it
   is not running, start the Ollama app, or run in a terminal:

   ```bat
   ollama serve
   ```

   (Leave that terminal open while using ProjectDNA.)
3. Verify: open http://localhost:11434/api/tags in a browser — it should
   return a JSON list of your installed models.

## 2. See which models you already have

```bat
ollama list
```

On this laptop the output is:

```
NAME                       ID              SIZE      MODIFIED
nomic-embed-text:latest    0a109f422b47    274 MB    6 months ago
qwen2.5:3b                 357c53fb659c    1.9 GB    6 months ago
```

These are exactly the two models ProjectDNA uses by default:

| Role | Model used |
|---|---|
| Chat (generation) | `qwen2.5:3b` |
| Embedding (similarity) | `nomic-embed-text:latest` |

**Both are already installed — no model download/pull is needed.**
`qwen2.5:3b` is a small, fast/light 3B model for laptop CPU use; its
answers are simpler than a larger model's, which is expected.

## 3. Pull only if a model is ever missing

Skip this — both models are already on this laptop. Only if one was
deleted, restore it once (needs internet):

```bat
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

## 4. Configure `backend\.env` + auto-detection

`setup.bat` creates `backend\.env` from `.env.example`, already preset
to your installed models — nothing to edit:

```ini
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_CHAT_MODEL=qwen2.5:3b
OLLAMA_EMBED_MODEL=nomic-embed-text:latest
```

**Auto-detection:** on startup and on every health check, ProjectDNA calls
`GET /api/tags`. If a configured model is installed, it is used. If not, a
sensible installed model is picked instead (chat preference:
qwen2.5:3b → qwen2.5 → llama3.1 → mistral → …; embedding preference:
nomic-embed-text:latest → nomic-embed-text → mxbai-embed-large → …). An embedding
model is never used for chat, and a chat model is never used for
embeddings. The backend terminal prints which models are in use, and
http://localhost:8000/api/health shows configured vs **active** models
plus your full installed list.

**If Ollama is not running, or no suitable model exists,** the app still
runs with clearly labelled fallbacks — extractive summaries, heuristic
gaps, rule-based recommendations, lexical similarity — and `/api/health`
explains what is missing. LLM output is never faked.

Restart the backend after editing `.env` (it is read at startup).

## 5. All `.env` variables

| Variable | Default | Meaning |
|---|---|---|
| `OLLAMA_BASE_URL` | `http://localhost:11434` | Local Ollama server |
| `OLLAMA_CHAT_MODEL` | `qwen2.5:3b` | Preferred chat model (auto-detect fallback) |
| `OLLAMA_EMBED_MODEL` | `nomic-embed-text:latest` | Preferred embedding model (auto-detect fallback) |
| `OLLAMA_TIMEOUT_SECONDS` | `300` | Chat request timeout (first call loads the model) |
| `OLLAMA_EMBED_TIMEOUT_SECONDS` | `120` | Embedding request timeout |
| `OPENALEX_MAILTO` | *(empty)* | Optional email for OpenAlex polite pool |
| `OPENALEX_API_KEY` | *(empty)* | **Optional, papers only.** Improves OpenAlex retrieval; without it the no-key Crossref fallback still works |
| `VECTOR_BACKEND` | `auto` | `auto` / `faiss` / `numpy` |
| `MAX_PAPERS` | `15` | Papers retrieved per analysis |

Switching embedding models is safe: the persisted FAISS index records the
model name and vector dimension, and a stale index is deleted and rebuilt
automatically. Cached embeddings are keyed by model name.

## 6. How ProjectDNA talks to Ollama

- Generation: `POST /api/chat` with `stream: false`, low temperature
  (0.2), `num_ctx: 8192`, `num_predict: 2048` — settings suited to the
  small local `qwen2.5:3b` on CPU; structured output uses
  `format: "json"` with tolerant parsing fallback. Chat timeout defaults
  to 300s to allow first-call model loading.
- Embeddings: `POST /api/embed` (batch), falling back to the older
  `POST /api/embeddings` on older Ollama versions. Vectors are
  L2-normalized, so FAISS inner product = cosine similarity.
- Discovery: `GET /api/tags` for auto-detection and health reporting.

See [../RUN_GUIDE.md](../RUN_GUIDE.md) for the simple run steps and
[TROUBLESHOOTING.md](TROUBLESHOOTING.md) for Ollama problems.
