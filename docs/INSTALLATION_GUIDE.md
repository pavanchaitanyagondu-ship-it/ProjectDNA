# Installation Guide — ProjectDNA

**Student:** Gondu Chaitanya Pavan · M.Tech Dissertation, Mid Review 1

ProjectDNA (local Ollama edition) runs entirely on a normal Windows
laptop: no GPU, no Docker, no cloud LLM, no API keys, no paid APIs. You
need Python 3.12, Node.js LTS, and Ollama with a chat + embedding model.
For the simplest steps see [../RUN_GUIDE.md](../RUN_GUIDE.md).

## 1. Prerequisites

| Requirement | Version | Check command | Where to get it |
|---|---|---|---|
| Python | 3.12 (64-bit) | `py -3.12 --version` or `python --version` | https://www.python.org/downloads/ — tick **"Add python.exe to PATH"** and install the `py` launcher |
| Node.js | LTS (includes npm) | `node --version` and `npm --version` | https://nodejs.org/ (LTS) |
| Internet | — | — | Needed for setup downloads and OpenAlex/Crossref paper retrieval only; LLM + embeddings are local |
| Ollama | Latest | `ollama --version`, `ollama list` | https://ollama.com/download — see [OLLAMA_SETUP.md](OLLAMA_SETUP.md) |

Notes:

- Python 3.12 is the target version; **3.12+ is required and Python 3.9 is
  too old** (the pinned dependencies will not install on it). `setup.bat`
  tries `py -3.12`, then `py -3.13`, then `python` if it is
  3.12+; if only an older Python (e.g. 3.9) is found it stops with install
  instructions instead of proceeding. If you have 3.9/3.11, install 3.12
  **alongside** it — 3.9 can stay — then close/reopen the terminal and
  verify with `py -3.12 --version`.
- No administrator rights are needed if Python/Node were installed per-user.
- Keep the project in a path you can write to. Paths with spaces are handled
  (all scripts quote paths), but very long paths can still cause Windows
  issues — a short path such as `C:\ProjectDNA` is safest.

## 2. Get the code

Unzip / clone the project so you have a `ProjectDNA` folder containing
`setup.bat`, `run.bat`, `backend\`, `frontend\`, and `docs\`.

## 3. One-time setup

From the `ProjectDNA` folder, double-click **`setup.bat`** or run it in a
terminal:

```bat
setup.bat
```

It will:

1. Check for Python 3.12+ (`py -3.12` preferred; 3.9 is rejected with
   instructions) and Node.js/npm, and stop with a clear message if either
   is missing or too old.
2. Create the backend virtual environment at `backend\.venv`.
3. Install backend dependencies: `pip install -r backend\requirements.txt`.
4. Install frontend dependencies in `frontend\` with `npm ci`
   (falling back to `npm install` if there is no `package-lock.json`).
5. Copy `backend\.env.example` to `backend\.env` **only if `.env` does not
   already exist** (your existing settings are never overwritten).
6. Create the data directories (`backend\data\` and subfolders).

Setup needs internet access for pip/npm downloads and can take a few minutes
the first time.

## 4. Set your Ollama models (no API key)

Make sure Ollama is running, then check what models you already have:

```bat
ollama list
```

Both models are **already installed on this laptop**, so no model
download/pull is needed. `backend\.env` is preset to them (shown below);
you do not need to edit it:

```ini
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_CHAT_MODEL=qwen2.5:3b
OLLAMA_EMBED_MODEL=nomic-embed-text:latest
```

Safety net only: if a named model is ever missing, ProjectDNA
auto-detects a suitable installed model instead. To restore a missing
model, pull it once:

```bat
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

Full model guide and variable table: [OLLAMA_SETUP.md](OLLAMA_SETUP.md).
`backend\.env` is git-ignored; never commit it.

## 5. Run

```bat
run.bat
```

This starts:

- Backend: Uvicorn `app.main:app` on **http://localhost:8000**
  (using `backend\.venv` Python), in its own window.
- Frontend: Vite dev server on **http://localhost:5173**, in its own window.
- Your default browser at http://localhost:5173.

Verify the backend separately if needed: open http://localhost:8000/api/health
— it shows whether Ollama is reachable, the configured vs **active**
(auto-detected) chat/embedding models, and your installed model list.

To stop: close the two terminal windows (or press `Ctrl+C` in each).

## 6. Run tests

```bat
test.bat
```

This runs the backend pytest suite via the venv Python. Mocked tests need
no Ollama or network; live checks are distinguished in
[TEST_RESULTS.md](TEST_RESULTS.md).

## 7. Manual setup (if you prefer not to use the scripts)

```bat
cd backend
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install --upgrade pip
.venv\Scripts\python -m pip install -r requirements.txt
copy .env.example .env
:: .env is preset to qwen2.5:3b + nomic-embed-text:latest (already installed)
.venv\Scripts\python -m uvicorn app.main:app --port 8000
```

Second terminal:

```bat
cd frontend
npm ci
npm run dev -- --port 5173
```

## 8. Updating dependencies later

```bat
backend\.venv\Scripts\python -m pip install -r backend\requirements.txt
cd frontend && npm ci
```

## Troubleshooting

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) — port already in use, missing
Python/Node, pip/npm failures, FAISS install issues (NumPy fallback), and
Ollama/model errors.
