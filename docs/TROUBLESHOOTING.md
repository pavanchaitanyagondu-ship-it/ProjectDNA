# Troubleshooting — ProjectDNA

**Student:** Gondu Chaitanya Pavan · M.Tech Dissertation, Mid Review 1

First checks for almost everything:

1. Is the backend running? Open http://localhost:8000/api/health
2. Is the frontend running? Open http://localhost:5173
3. Read the error in the backend terminal window — it usually names the cause.
4. Is Ollama running? `ollama list` should work, and http://localhost:8000/api/health should show `ollama.reachable: true` with active chat/embed models.

## Setup problems

### `setup.bat` says Python not found / Python too old (e.g. 3.9.10)
- ProjectDNA needs Python **3.12 or newer**; Python 3.11 and older
  cannot install the required packages, so `setup.bat` stops instead of
  proceeding with it.
- Install Python 3.12 (64-bit) from https://www.python.org/downloads/,
  ticking **"Add python.exe to PATH"** and the `py` launcher option.
  Older Pythons can stay installed — 3.12 installs alongside them.
- Close the old CMD window, open a **new** terminal and verify:
  `py -3.12 --version`. Then re-run `setup.bat`.
- If an old `backend\.venv` was created with 3.9, `setup.bat` will say
  so: delete or rename `backend\.venv` and re-run `setup.bat`.

### `setup.bat` says Node/npm not found
- Install Node.js LTS from https://nodejs.org/, open a new terminal, verify
  `node --version` and `npm --version`, re-run `setup.bat`.

### pip install fails / is very slow
- Check internet; retry (transient network failures are common).
- Upgrade pip inside the venv:
  `backend\.venv\Scripts\python -m pip install --upgrade pip`
- Corporate/college proxy or antivirus can block downloads — try another
  network; do not disable security tools without permission.

### FAISS fails to install
- FAISS CPU wheels depend on Python version/platform. Use Python 3.12 64-bit.
- If FAISS still cannot install, ProjectDNA's documented **NumPy cosine
  fallback** provides the same ranking maths (inner product on normalized
  vectors). Note which method ran when reporting similarity results.

### npm ci fails
- `npm ci` needs `frontend\package-lock.json`; `setup.bat` falls back to
  `npm install` when the lockfile is absent.
- Delete `frontend\node_modules` and re-run `setup.bat` for a clean install.
- Check Node is LTS and npm is the version bundled with it.

### Path with spaces / very long path errors
- Scripts quote all paths, so spaces are handled. Very long nested paths can
  still hit Windows limits — move the project to a short path, e.g.
  `C:\ProjectDNA`, and re-run `setup.bat`.

## Run problems

### Port 8000 or 5173 already in use
- Another backend/frontend (or other app) is already running. Close the old
  terminal windows, or find the process:
  `netstat -ano | findstr :8000` then stop that PID if it is your old server.
- Then re-run `run.bat`. Do not run two backends against the same database.

### Browser opens but page is blank / cannot connect
- Wait a few seconds for Vite to finish starting, then refresh.
- Confirm the frontend terminal shows the Vite URL on port 5173 and the
  backend terminal shows Uvicorn on port 8000 with no traceback.
- Check http://localhost:8000/api/health directly.

### Frontend loads but analysis never completes
- Read the backend terminal: literature/Ollama errors appear there.
- Check internet (papers), that Ollama is running, and the active models
  at http://localhost:8000/api/health. Local generation can take a while,
  especially the first call while the model loads.
- Poll status manually: `GET http://localhost:8000/api/analysis/{id}/status`.
- A failed analysis should report **failed** honestly — if it hangs, restart
  the backend and re-submit; keep the error text for the report.

## Ollama / model problems

### Ollama not reachable (`ollama.reachable: false` in /api/health)
- Start the Ollama app, or run `ollama serve` in a terminal and leave it open.
- Verify in a browser: http://localhost:11434/api/tags should list models.
- Check `OLLAMA_BASE_URL` in `backend\.env` (default
  `http://localhost:11434`), then restart the backend.
- While Ollama is down the app still runs with labelled fallbacks
  (extractive summaries, heuristic gaps, rule-based recommendations,
  lexical similarity) — it does not fake LLM output.

### Model not found / wrong model being used
- Run `ollama list` and compare with `OLLAMA_CHAT_MODEL` /
  `OLLAMA_EMBED_MODEL` in `backend\.env`. Names must match, including the
  tag (e.g. `qwen2.5:3b`).
- If the configured model is missing, ProjectDNA auto-detects a suitable
  installed model; `/api/health` shows configured vs active models and
  the full installed list. To force a model, set it in `.env` and restart
  the backend (`.env` is read at startup).
- Both models (`qwen2.5:3b`, `nomic-embed-text:latest`) are already
  installed on this laptop, so normally nothing needs pulling. Only if
  one was deleted, restore it once: `ollama pull qwen2.5:3b` and/or
  `ollama pull nomic-embed-text` (needs internet + disk space).

### No embedding model (similarity says "lexical")
- `nomic-embed-text:latest` is already installed on this laptop; first
  check Ollama is running and `OLLAMA_EMBED_MODEL=nomic-embed-text:latest`
  in `backend\.env`, then restart the backend. Only if it was deleted,
  restore it: `ollama pull nomic-embed-text`, then restart backend.
- After switching embedding models, the old FAISS index is detected as
  stale (model/dimension recorded) and rebuilt automatically.

### Very slow first response
- Normal: Ollama loads `qwen2.5:3b` into RAM on first use; later calls
  are faster. It is a small, light 3B model, so it runs well on a laptop
  CPU; close heavy apps if RAM is tight.
- Timeouts are generous by default (`OLLAMA_TIMEOUT_SECONDS=300`).

### OpenAlex returns few/no papers
- Very narrow/odd title wording: broaden the description with domain terms.
- OpenAlex outage/rate limit: Crossref fallback should engage and label
  its source. `OPENALEX_API_KEY` in `.env` is optional and only improves
  OpenAlex retrieval; without it the no-key Crossref fallback still works.
- Set `OPENALEX_MAILTO` in `.env` for the polite pool (faster/more reliable).
- Papers without abstracts are shown with metadata only — that is correct
  behaviour, not a bug; no abstract is invented.

## Data problems

### History empty / database errors
- Ensure `backend\data\` exists (`setup.bat` creates it) and is writable.
- Deleting `backend\data\*.db` resets history/cache — only do this
  intentionally; it cannot be undone. Back up first if the history matters
  for the review.

### Similarity results look unexpected
- Confirm whether FAISS or the NumPy fallback ran, and which embedding model
  was configured. Scores are computed values, not fixed expectations.
- Remember the 40 example projects are labelled illustrative data.

### Stale/cached results
- Cached literature is labelled cached. To force fresh retrieval, use a
  changed query or clear the cache/database intentionally (see above) —
  and report live vs cached accurately either way.

## Still stuck?

Capture: the exact error text, backend terminal output, Python/Node versions
(`py -3.12 --version`, `node --version`, `ollama list`), the
`/api/health` output, and the steps to reproduce. See also
[INSTALLATION_GUIDE.md](INSTALLATION_GUIDE.md) and
[OLLAMA_SETUP.md](OLLAMA_SETUP.md).
