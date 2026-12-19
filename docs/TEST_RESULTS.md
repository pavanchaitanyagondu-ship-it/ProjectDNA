# Test Results — ProjectDNA (local Ollama edition)

**Student:** Gondu Chaitanya Pavan · M.Tech Dissertation, Mid Review 1

> **Status: 18/18 automated tests passed (mocked), 2026-12-19.**
> That is the 14 spec tests (F01–F08, A01–A03, I01–I03) plus 4 Ollama
> HTTP unit tests. External services are mocked/stubbed in the automated
> suite (paper retrieval stubbed; Ollama pointed at a dead local port for
> the fallback tests, and its HTTP API mocked for the unit tests), so
> these results verify ProjectDNA's own logic deterministically; they do
> **not** prove a live Ollama install behaves as expected. Live checks are
> recorded separately below, and anything not yet run live is marked
> **Not run / Pending** — never as passed.
>
> History: the previous cloud edition passed 14/14 mocked tests on
> 2026-12-18 with the same F/A/I definitions. This edition keeps those
> definitions exactly and replaces the cloud LLM/embeddings with local
> Ollama.

## How to run

```bat
test.bat
```

(equivalent: `backend\.venv\Scripts\python -m pytest backend\tests -v`)

## Functional tests (F01–F08) — mocked

| ID | Description | Status |
|---|---|---|
| F01 | Valid project idea initializes the workflow (6 agents tracked) | Passed (mocked) — 2026-12-19 |
| F02 | Empty description produces a validation error (HTTP 422) | Passed (mocked) — 2026-12-19 |
| F03 | Research search returns records with source and source URL | Passed (mocked) — 2026-12-19 |
| F04 | Similarity search returns ranked results (scores descending) | Passed (mocked) — 2026-12-19 |
| F05 | Gap analysis returns evidence-linked suggestions (IDs validate against retrieved papers) | Passed (mocked) — 2026-12-19 |
| F06 | Technology agent provides reasoned recommendations | Passed (mocked) — 2026-12-19 |
| F07 | Report consolidates agent outputs; graph and history retrievable | Passed (mocked) — 2026-12-19 |
| F08 | Ambiguous input receives a controlled response (no crash) | Passed (mocked) — 2026-12-19 |

## AI validation tests (A01–A03) — mocked

| ID | Description | Status |
|---|---|---|
| A01 | Relevant research query generation retrieves relevant terms (crop/disease/leaf) | Passed (mocked) — 2026-12-19 |
| A02 | Equivalent descriptions receive related (overlapping) semantic results | Passed (mocked) — 2026-12-19 |
| A03 | Unrelated description receives its own relevant ranking, distinct from the crop example | Passed (mocked) — 2026-12-19 |

## Integration tests (I01–I03) — mocked

| ID | Description | Status |
|---|---|---|
| I01 | Research API unavailable → partial results with recorded error, no crash | Passed (mocked) — 2026-12-19 |
| I02 | LLM unavailable (Ollama unreachable) → labelled heuristic gaps, rule-based recommendations, lexical similarity fallback; `/api/health` reports Ollama unreachable with no active models | Passed (mocked) — 2026-12-19 |
| I03 | Vector index unavailable → missing index handled; FAISS/NumPy search still works | Passed (mocked) — 2026-12-19 |

## Ollama unit tests (mocked HTTP) — 2026-12-19

| Test | What it verifies | Status |
|---|---|---|
| Auto-detection / defaults | Defaults are exactly the target laptop's installed models (`qwen2.5:3b` chat, `nomic-embed-text:latest` embeddings); mocked `/api/tags` with those two → both used directly as active models, installed list reported | Passed (mocked) |
| Role separation | Only an embedding model installed → chat model is `None` (never cross-used) | Passed (mocked) |
| Chat JSON | `POST /api/chat` to `qwen2.5:3b` with `stream:false`, `format:"json"`, options temperature 0.2 / `num_ctx` 8192 / `num_predict` 2048; wrapped array `{"queries":[...]}` unwrapped tolerantly | Passed (mocked) |
| Embed shapes | `POST /api/embed` batch shape parsed + normalized; 404 falls back to legacy `POST /api/embeddings` shape | Passed (mocked) |

## Run record

| Field | Value |
|---|---|
| Last run date | 2026-12-19 |
| Command | `pytest tests -q` (backend) |
| Summary | **18 passed**, 0 failed, 0 skipped |
| Environment | Build environment, Python 3.12.3 (Windows target: Python 3.12); no Ollama in build environment, no API keys |
| Frontend | `npm run build` succeeded 2026-12-19 for this edition |

## Live checks (separate from the mocked suite)

- **Mock-Ollama end-to-end smoke test — 2026-12-19:** a local fake Ollama
  HTTP server (canned `/api/tags`, `/api/chat`, `/api/embed` responses;
  paper retrieval stubbed) was run against the real backend. Health
  reported reachable with auto-detected chat `qwen2.5:7b` (the then-
  configured default absent) and embedding `nomic-embed-text:latest`; the
  crop-disease analysis completed with LLM-generated queries, summaries,
  evidence-linked gaps and recommendations, and similarity labelled
  "Cosine similarity of local Ollama embeddings". This verifies the
  Ollama integration code paths, **not** a real Ollama install or real
  model output quality.
- **Previous edition live smoke test — 2026-12-18:** backend booted,
  `GET /api/health` OK, Swagger `/docs` HTTP 200, crop-disease analysis
  completed with 15 real papers via Crossref fallback (OpenAlex returned
  HTTP 429 without a personal key on the build network), labelled lexical
  similarity, heuristic gaps, rule-based recommendations, graph of
  49 nodes / 48 edges. Paper-retrieval code is unchanged in this edition.
- **Defaults set to the target laptop's exact models — 2026-12-19:**
  `ollama list` on the laptop shows `qwen2.5:3b` (1.9 GB) and
  `nomic-embed-text:latest` (274 MB); defaults in code/`.env.example`/docs
  now match those tags exactly, so no model pull is needed. Backend suite
  re-run after the change: **18 passed** (mocked, same day).
- **Not run / Pending (target laptop):** live Ollama generation and
  embeddings with `qwen2.5:3b` + `nomic-embed-text:latest`, live OpenAlex retrieval
  with/without `OPENALEX_API_KEY`, Windows `setup.bat` / `run.bat` /
  `test.bat` execution, and application screenshots. Record model names
  (`ollama list`), `/api/health` output, and the run date here when these
  are executed.
