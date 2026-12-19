# ProjectDNA — Agentic AI Research Intelligence Platform

**M.Tech Dissertation — Mid Review 1**
**Student:** Gondu Chaitanya Pavan

> ProjectDNA helps a researcher check whether a proposed project is novel,
> what prior work it overlaps with, where the research gaps are, and which
> technologies the evidence supports — with every claim linked back to
> retrieved papers, not invented.

A user submits a project title and description. A LangGraph-orchestrated
multi-agent pipeline retrieves real papers, compares the proposal against
prior projects, identifies evidence-linked gaps, recommends technologies,
builds a knowledge graph, and consolidates everything into one report.

---

## What it does

1. **Research Agent** — searches [OpenAlex](https://openalex.org) (primary)
   with [Crossref](https://www.crossref.org) as fallback, retrieves
   10–20 papers, reconstructs abstracts from OpenAlex's inverted index,
   deduplicates, and caches results.
2. **Similarity Agent** — embeds the proposal and a labelled set of
   40 illustrative example projects with local Ollama embeddings, ranks them by
   cosine similarity (FAISS CPU inner-product on L2-normalized vectors, or
   a documented NumPy cosine fallback), and returns the top 5.
3. **Gap Analysis Agent** — produces 3–5 research gaps, each linked to
   specific evidence IDs and labelled *explicit* (stated in a source) or
   *inferred* (reasoned from sources).
4. **Technology Recommendation Agent** — recommends technologies grounded
   in the retrieved evidence, with rationale.
5. **Knowledge Graph** — a NetworkX graph connecting the proposal, papers,
   gaps, and technologies.
6. **Report Consolidator** — assembles the final structured report.

This is **genuine RAG**: retrieved abstracts plus evidence IDs are placed in
the LLM context, and cited evidence IDs in the model's output are validated
against the retrieved set before the report is returned. Citations that do
not resolve to a retrieved paper are not presented as evidence.

## Features (Mid Review 1, ~60% scope)

- Project submission (title + description) with asynchronous analysis and
  status polling
- Live literature retrieval (OpenAlex → Crossref fallback) with caching;
  cached results are labelled as cached, never presented as live
- Semantic similarity against 40 labelled illustrative example projects
  (top 5, with scores from the actual embedding run)
- Evidence-linked gap analysis (3–5 gaps, explicit vs inferred)
- Technology recommendations with evidence-based rationale
- Interactive knowledge graph (React Flow)
- Similarity / analytics charts (Recharts)
- Analysis history persisted in SQLite
- Runs locally on your own laptop — Ollama models, no API keys, no paid APIs, no GPU required (internet only for paper retrieval)

Planned for Mid Review 2: Graph RAG, hybrid retrieval, reranking,
cross-paper gap analysis, citation network, PDF export, and comparative
evaluation. See [docs/MID_REVIEW_2_ROADMAP.md](docs/MID_REVIEW_2_ROADMAP.md).

## Tech stack

| Layer | Technology |
|---|---|
| Frontend | React, Vite, Tailwind CSS, Axios, Lucide icons, React Flow, Recharts |
| Backend | Python 3.12, FastAPI, Uvicorn, Pydantic, HTTPX, LangGraph, python-dotenv |
| LLM (generation) | Local Ollama, default `qwen2.5:3b` (configurable; auto-detects installed models) |
| Embeddings | Local Ollama, default `nomic-embed-text:latest` (configurable; auto-detects installed models) |
| Fallbacks | Labelled extractive/heuristic/rule-based/lexical fallbacks if Ollama or a model is unavailable |
| Vector search | FAISS CPU (inner-product on normalized vectors) or NumPy cosine fallback |
| Database | SQLite + SQLAlchemy |
| Graph | NetworkX |
| Literature APIs | OpenAlex (primary), Crossref (fallback) — both free, no key required |

**Local-only edition:** the LLM and embeddings run on this laptop through
[Ollama](https://ollama.com) — no cloud LLM, no API keys, nothing to share
or host. Internet is used only to retrieve papers (OpenAlex/Crossref).
Not used: GPU, Docker, paid APIs.

The defaults are the exact models already installed on this laptop —
chat `qwen2.5:3b` + embedding `nomic-embed-text:latest` — so **no model
download/pull is needed**. They are preset in `backend/.env`
(`OLLAMA_CHAT_MODEL` / `OLLAMA_EMBED_MODEL`); auto-detection remains as a
safety net if a model is ever missing, and the active models are reported
at `GET /api/health` (see [docs/OLLAMA_SETUP.md](docs/OLLAMA_SETUP.md)).

## Quick start (Windows)

Prerequisites: **Python 3.12**, **Node.js LTS** (with npm), and
**Ollama** installed and running (`qwen2.5:3b` +
`nomic-embed-text:latest` already installed). See
[RUN_GUIDE.md](RUN_GUIDE.md) for the simple step-by-step, and
[docs/OLLAMA_SETUP.md](docs/OLLAMA_SETUP.md) for models.

```bat
:: 1. One-time setup (venv, dependencies, .env, data folders)
setup.bat

:: 2. Make sure Ollama is running (ollama list shows qwen2.5:3b +
::    nomic-embed-text:latest, already installed) - no API key, no pull

:: 3. Run backend + frontend and open the browser
run.bat

:: 4. Run backend tests
test.bat
```

- Frontend: http://localhost:5173
- Backend API: http://localhost:8000 (health check: `GET /api/health`)

Manual equivalent:

```bat
cd backend
py -3.12 -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m uvicorn app.main:app --port 8000
:: in a second terminal:
cd frontend
npm ci
npm run dev -- --port 5173
```

## Project structure

```
ProjectDNA/
├── README.md
├── setup.bat                  Windows one-time setup
├── run.bat                    Start backend + frontend
├── test.bat                   Run backend tests
├── .gitignore
├── docs/
│   ├── INSTALLATION_GUIDE.md
│   ├── ARCHITECTURE.md        Mermaid diagrams + agent specs
│   ├── OLLAMA_SETUP.md        Local models, .env variables
│   ├── MID_REVIEW_1_REPORT.md Scope, weeks 1–8, limitations
│   ├── MID_REVIEW_2_ROADMAP.md
│   ├── TEST_RESULTS.md        F01–F08, A01–A03, I01–I03
│   ├── DEMO_GUIDE.md          Crop-disease demo scenario
│   └── TROUBLESHOOTING.md
├── backend/
│   ├── requirements.txt
│   ├── .env.example           Template — copy to .env, set model names
│   ├── .env                   Your settings (git-ignored, never commit)
│   ├── app/
│   │   ├── main.py            FastAPI app entry point
│   │   ├── agents/            LangGraph orchestrator + agents
│   │   ├── services/          OpenAlex/Crossref, Ollama, FAISS/NumPy
│   │   ├── routes/            API endpoints
│   │   ├── schemas/           Pydantic models
│   │   └── database/          SQLAlchemy models / SQLite
│   ├── data/                  SQLite DB, cache, FAISS index (git-ignored)
│   └── tests/                 pytest suite (mocked + live distinguished)
└── frontend/
    ├── package.json
    └── src/                   React + Vite + Tailwind UI
```

## API endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Backend health check |
| POST | `/api/analyze` | Submit a project for analysis |
| GET | `/api/analysis/{id}/status` | Poll analysis progress |
| GET | `/api/analysis/{id}` | Full consolidated report |
| GET | `/api/history` | Past analyses |
| GET | `/api/analysis/{id}/papers` | Retrieved papers |
| GET | `/api/analysis/{id}/similarity` | Top-5 similar projects |
| GET | `/api/analysis/{id}/gaps` | Evidence-linked gaps |
| GET | `/api/analysis/{id}/recommendations` | Technology recommendations |
| GET | `/api/analysis/{id}/graph` | Knowledge-graph nodes/edges |

## Honesty & data notes

These rules govern the whole project and its dissertation:

- **No fabricated papers, scores, or results.** Papers come from OpenAlex /
  Crossref at runtime. Similarity scores come from the actual embedding run.
- **Sample data is labelled.** The 40 example projects used for similarity
  are *illustrative examples*, labelled as such in the UI and docs — they are
  not claimed to be a real institutional project database.
- **Cached ≠ live.** If a result is served from cache, it is labelled cached.
- **Unexecuted = Not run / Pending.** Tests or evaluations that have not been
  run are reported that way (see [docs/TEST_RESULTS.md](docs/TEST_RESULTS.md)),
  never as passes.
- **Evidence-linked claims.** Gaps and recommendations cite evidence IDs that
  are validated against the retrieved papers; explicit vs inferred is stated.
- **Demo scenario is illustrative.** "AI-Powered Crop Disease Detection Using
  Deep Learning" (see [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md)) is a demo
  input, not a claim about a real deployed system.
- **Local models, no keys.** The LLM and embeddings run locally via Ollama;
  no API key is needed for them. The only optional key is
  `OPENALEX_API_KEY` (papers only), kept in `backend/.env`.

## Documentation

- [Installation Guide](docs/INSTALLATION_GUIDE.md)
- [Architecture](docs/ARCHITECTURE.md)
- [Ollama Setup Guide](docs/OLLAMA_SETUP.md)
- [Mid Review 1 Report](docs/MID_REVIEW_1_REPORT.md)
- [Mid Review 2 Roadmap](docs/MID_REVIEW_2_ROADMAP.md)
- [Test Results](docs/TEST_RESULTS.md)
- [Demo Guide](docs/DEMO_GUIDE.md)
- [Troubleshooting](docs/TROUBLESHOOTING.md)
