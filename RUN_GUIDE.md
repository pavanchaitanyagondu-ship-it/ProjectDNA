# ProjectDNA — Run Guide (local Ollama edition)

Simple step-by-step to run ProjectDNA **on your own Windows laptop**.
The AI models run locally through Ollama — **no API keys, no cloud, no
sharing/hosting needed**. Internet is used only to fetch research papers
(and for the one-time setup downloads).

---

## Step 1 — Install the prerequisites (one time)

1. **Python 3.12 (64-bit)** — https://www.python.org/downloads/
   Tick **"Add python.exe to PATH"** AND the **py launcher** option
   during installation.
   > **Python 3.11 and older are too old** for this project (needs
   > 3.12+; pinned numpy/networkx require it). Install Python 3.12
   > **alongside** it — 3.9 can stay, nothing breaks. Then close and
   > reopen Command Prompt and verify: `py -3.12 --version`.
   > `setup.bat` checks this and stops with instructions if only an
   > old Python is found; it will not proceed with 3.9.
2. **Node.js LTS** — https://nodejs.org/ (includes npm)
3. **Ollama** — https://ollama.com/download
   Install it and make sure it is running (icon in the system tray).
   If it is not running, open the Ollama app, or run `ollama serve`
   in a terminal and leave that window open.

## Step 2 — Check your Ollama models

Open Command Prompt / PowerShell and run:

```bat
ollama list
```

ProjectDNA is preset to use **your two installed models** — you should
see exactly these in the list:

```
NAME                       ID              SIZE      MODIFIED
nomic-embed-text:latest    0a109f422b47    274 MB    6 months ago
qwen2.5:3b                 357c53fb659c    1.9 GB    6 months ago
```

- Chat (generation): `qwen2.5:3b`
- Embedding (similarity): `nomic-embed-text:latest`

**Both are already on your laptop — no model download/pull is needed.**
Only if one is ever missing from `ollama list` (e.g. deleted), restore it
once (needs internet):

```bat
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

> `qwen2.5:3b` is a small 3B model: fast and light on a laptop CPU, but
> its answers will be simpler/shorter than a bigger model's. That is
> expected — the evidence, scores, and graph still come from real data.

## Step 3 — Unzip the project

Unzip `ProjectDNA_Ollama_Local.zip` to a short path, e.g. `C:\ProjectDNA`.
Open that folder — you should see `setup.bat`, `run.bat`, `test.bat`,
`backend\`, `frontend\`, `docs\`.

## Step 4 — One-time setup

Double-click **`setup.bat`** (or run it in a terminal inside the folder).
It checks Python/Node, creates the backend virtual environment, installs
backend + frontend dependencies, and creates `backend\.env`.
First time takes a few minutes. Wait for "Setup complete."

## Step 5 — Check `backend\.env` (already preset, nothing to type)

`setup.bat` creates `backend\.env` already set to your models:

```ini
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_CHAT_MODEL=qwen2.5:3b
OLLAMA_EMBED_MODEL=nomic-embed-text:latest
```

You do not need to edit anything. (Auto-detection is only a safety net if
a model is ever missing. No API key is needed anywhere.)

## Step 6 — Run it

Make sure **Ollama is running**, then double-click **`run.bat`**.
Two terminal windows open (backend + frontend) and your browser opens:

- **App:** http://localhost:5173
- **Backend:** http://localhost:8000
- **API docs:** http://localhost:8000/docs

The backend window prints which models are being used, e.g.
`[ProjectDNA] Using Ollama chat model 'qwen2.5:3b' and embedding model 'nomic-embed-text:latest'.`

## Step 7 — Verify Ollama + models (30 seconds)

Open http://localhost:8000/api/health — check:

- `"ollama": { "reachable": true, ... }`
- `"active_chat_model"` and `"active_embed_model"` show your models
- `"installed_models"` lists everything from `ollama list`

If `reachable` is `false`, Ollama is not running (Step 1). If an active
model is `null`, that kind of model is missing (Step 2). The app still
runs with labelled fallbacks meanwhile, but real AI output needs Ollama.

## Step 8 — Try it

In the app: **New Analysis** → use the sample project button
("AI-Powered Crop Disease Detection Using Deep Learning") or enter your
own title + description → watch the agents run → explore Papers,
Similarity, Gaps, Recommendations, and the Knowledge Graph.

> The **first** analysis can be slow (Ollama loads `qwen2.5:3b` into
> memory). Later ones are faster. A full analysis on a laptop CPU may
> still take a minute or a few — that is normal.

## Step 9 — Run the tests (optional)

Double-click **`test.bat`** — runs the backend test suite (mocked; needs
no Ollama or internet). Expected: all tests pass. Details:
`docs\TEST_RESULTS.md`.

## Stopping

Close the backend and frontend terminal windows (or press `Ctrl+C` in
each). Ollama can stay running in the tray.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| **Ollama not running** (`reachable: false`) | Start the Ollama app or run `ollama serve`. Check http://localhost:11434/api/tags in a browser. Then restart `run.bat`. |
| **Model not found** | Both models are already installed; check `ollama list` shows `qwen2.5:3b` + `nomic-embed-text:latest` and `backend\.env` matches. Only if one was deleted: `ollama pull qwen2.5:3b` / `ollama pull nomic-embed-text`. Restart backend after editing `.env`; see `/api/health`. |
| **Embedding model missing** (similarity says "lexical") | Check Ollama is running first. If `nomic-embed-text:latest` was deleted: `ollama pull nomic-embed-text`, restart backend. Similarity then becomes semantic; the old index rebuilds automatically. |
| **Port already in use** (8000 / 5173) | An old ProjectDNA window is still open — close it, or find the process: `netstat -ano \| findstr :8000`. Then re-run `run.bat`. |
| **Slow first response** | Normal: first run loads `qwen2.5:3b` into memory. It is a light 3B model, so later calls are faster. |
| **Page blank / won't connect** | Wait a few seconds, refresh. Confirm both terminal windows show no errors; check http://localhost:8000/api/health. |
| **No papers retrieved** | Check internet (papers come from OpenAlex/Crossref). Broaden the project description. |
| **setup.bat says Python too old** (e.g. 3.9.10) | Install Python **3.12 64-bit** from python.org (tick "Add python.exe to PATH" + py launcher); 3.9 can stay installed alongside. Close/reopen CMD, verify `py -3.12 --version`, re-run `setup.bat`. |
| **setup.bat errors** | Python 3.12 / Node LTS missing or not on PATH — reinstall, open a **new** terminal, re-run `setup.bat`. More: `docs\TROUBLESHOOTING.md`. |

More detail: `docs\OLLAMA_SETUP.md` (models), `docs\INSTALLATION_GUIDE.md`,
`docs\TROUBLESHOOTING.md`, `docs\DEMO_GUIDE.md`.
