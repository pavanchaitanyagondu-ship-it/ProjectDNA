# Architecture — ProjectDNA

**Student:** Gondu Chaitanya Pavan · M.Tech Dissertation, Mid Review 1

ProjectDNA is an agentic AI research intelligence platform. A LangGraph
orchestrator coordinates specialised agents; deterministic code handles
retrieval, deduplication, ranking, validation, and persistence, while the
LLM is used only for language tasks (gap analysis, recommendations,
consolidation) over retrieved evidence — genuine RAG, with cited evidence
IDs validated against the retrieved set.

## System architecture

```mermaid
flowchart TB
    subgraph FE["Frontend — React / Vite / Tailwind"]
        UI["Submission form, report views,<br/>React Flow graph, Recharts"]
    end

    subgraph BE["Backend — Python 3.12 / FastAPI"]
        API["REST API<br/>/api/health, /api/analyze,<br/>/api/analysis/{id}/..., /api/history"]
        ORCH["LangGraph Orchestrator"]
        RA["Research Agent"]
        SA["Similarity Agent"]
        GA["Gap Analysis Agent"]
        TA["Technology Recommendation Agent"]
        KG["Knowledge Graph Builder<br/>(NetworkX)"]
        RC["Report Consolidator"]
        DB[("SQLite + SQLAlchemy<br/>analyses, papers, cache")]
    end

    subgraph EXT["External free services (papers only)"]
        OA["OpenAlex API<br/>(primary literature)"]
        CR["Crossref API<br/>(fallback literature)"]
    end

    subgraph OLL["Local Ollama (this laptop)"]
        GEM["Ollama chat model<br/>default qwen2.5:3b<br/>auto-detected"]
        EMB["Ollama embedding model<br/>default nomic-embed-text:latest<br/>auto-detected"]
    end

    subgraph LOCAL["Local data"]
        EX["40 labelled illustrative<br/>example projects"]
        VEC["FAISS CPU index<br/>or NumPy cosine fallback"]
    end

    UI -->|"Axios, JSON"| API
    API --> ORCH
    ORCH --> RA --> SA --> GA --> TA --> KG --> RC
    RC --> API
    RA --> OA
    RA -.->|"fallback"| CR
    SA --> EMB
    SA --> EX
    SA --> VEC
    GA --> GEM
    TA --> GEM
    RC --> GEM
    RA <--> DB
    RC --> DB
    API <--> DB
```

Key boundaries:

- **Local-only models.** Generation and embeddings run on this laptop via
  Ollama (`http://localhost:11434`); no cloud LLM and no API keys. The
  frontend talks only to the FastAPI backend.
- **Model auto-detection.** Configured models (`OLLAMA_CHAT_MODEL`,
  `OLLAMA_EMBED_MODEL`) are used if installed; otherwise a suitable
  installed model is picked from `GET /api/tags` (embedding models are
  never used for chat or vice versa) and reported at `GET /api/health`.
  If Ollama or a model is missing, labelled fallbacks run instead.
- **No GPU / Docker / paid APIs.** Internet is used only for literature
  retrieval (OpenAlex/Crossref, free; Crossref needs no key).
- **Deterministic where it matters.** Retrieval, abstract reconstruction,
  deduplication, similarity ranking, citation validation, and persistence are
  plain code. The LLM reasons over evidence; it does not invent the evidence.

## Analysis workflow (sequence)

```mermaid
sequenceDiagram
    actor User
    participant FE as Frontend (React)
    participant API as FastAPI
    participant ORCH as LangGraph Orchestrator
    participant RA as Research Agent
    participant OA as OpenAlex / Crossref
    participant SA as Similarity Agent
    participant GEM as Ollama (local)
    participant GA as Gap Analysis Agent
    participant TA as Tech Recommendation Agent
    participant KG as Knowledge Graph (NetworkX)
    participant RC as Report Consolidator
    participant DB as SQLite

    User->>FE: Submit title + description
    FE->>API: POST /api/analyze
    API->>DB: Create analysis record (pending)
    API-->>FE: analysis id
    API->>ORCH: Start workflow (async)

    ORCH->>RA: Retrieve literature
    RA->>OA: Search (OpenAlex primary)
    alt OpenAlex unavailable / insufficient
        RA->>OA: Fallback search (Crossref)
    end
    OA-->>RA: 10–20 papers (metadata + inverted-index abstracts)
    RA->>RA: Reconstruct abstracts, dedupe, assign evidence IDs, cache
    RA-->>ORCH: Papers with evidence IDs

    ORCH->>SA: Compare with example projects
    SA->>GEM: Embed proposal + papers + 40 illustrative examples (/api/embed)
    GEM-->>SA: Embedding vectors
    SA->>SA: Normalize, FAISS inner-product (or NumPy cosine), top 5
    SA-->>ORCH: Top-5 similar projects + scores

    ORCH->>GA: Analyse gaps (RAG)
    GA->>GEM: Abstracts + evidence IDs in context
    GEM-->>GA: 3–5 gaps citing evidence IDs (explicit / inferred)
    GA->>GA: Validate cited IDs against retrieved set
    GA-->>ORCH: Validated evidence-linked gaps

    ORCH->>TA: Recommend technologies (RAG)
    TA->>GEM: Evidence + gaps in context
    GEM-->>TA: Recommendations citing evidence IDs
    TA->>TA: Validate cited IDs
    TA-->>ORCH: Validated recommendations

    ORCH->>KG: Build graph (proposal, papers, gaps, technologies)
    KG-->>ORCH: Nodes + edges
    ORCH->>RC: Consolidate report
    RC->>DB: Persist report + artefacts
    RC-->>ORCH: Final report

    loop Until complete
        FE->>API: GET /api/analysis/{id}/status
        API-->>FE: running / completed / failed
    end
    FE->>API: GET /api/analysis/{id} (+ papers/similarity/gaps/recommendations/graph)
    API-->>FE: Report data
    FE-->>User: Report, charts, interactive graph
```

## Agents

### 1. LangGraph Orchestrator

- **Responsibility:** Owns the workflow graph and shared state; runs agents
  in order, tracks status (`pending → running → completed / failed`),
  handles agent failures without fabricating partial results, and persists
  progress so the frontend can poll `GET /api/analysis/{id}/status`.
- **Inputs:** Project title + description; analysis ID.
- **Processing:** State machine over Research → Similarity → Gap Analysis →
  Technology Recommendation → Knowledge Graph → Consolidation. Each node
  reads/writes typed state (Pydantic schemas).
- **Outputs:** Completed analysis state; status transitions in SQLite.

### 2. Research Agent

- **Responsibility:** Retrieve real, citable literature for the proposal.
- **Inputs:** Title + description (search query derived from them).
- **Processing:**
  - Query **OpenAlex** (primary) via HTTPX, using the polite pool
    (`mailto` parameter, see API setup guide).
  - If OpenAlex fails or returns too little, fall back to **Crossref**.
  - Retrieve **10–20 papers**; reconstruct each abstract from OpenAlex's
    `abstract_inverted_index` (word → positions) into plain text.
  - **Deduplicate** (e.g. by DOI / normalised title), assign stable
    **evidence IDs** (e.g. `E1`, `E2`, …), and **cache** results in SQLite.
    Cached results are labelled cached — never presented as live.
  - Papers without an abstract are kept with metadata only and marked as
    such; no abstract text is invented.
- **Outputs:** List of papers (title, authors, year, venue, DOI/URL,
  abstract if available, source = OpenAlex/Crossref, evidence ID,
  cached/live flag).

### 3. Similarity Agent

- **Responsibility:** Estimate overlap with prior projects.
- **Inputs:** Proposal text; the **40 labelled illustrative example
  projects** (sample data, labelled as illustrative in UI/docs — not a real
  institutional database).
- **Processing:**
  - Embed proposal, papers, and examples with local Ollama embeddings
    (default `nomic-embed-text:latest`, configurable/auto-detected) via
    `POST /api/embed` (legacy `/api/embeddings` fallback). The persisted
    index records model name + vector dimension; a model change deletes
    the stale index and rebuilds it.
  - L2-normalize vectors; rank with **FAISS CPU inner-product** search
    (inner product on normalized vectors = cosine similarity). If FAISS is
    unavailable on the machine, use the documented **NumPy cosine fallback**
    with identical maths.
  - Return the **top 5** with their actual computed scores.
- **Outputs:** Top-5 similar example projects with similarity scores and the
  method used (FAISS / NumPy fallback). Scores are whatever the run
  computes — never pre-written.

### 4. Gap Analysis Agent (RAG)

- **Responsibility:** Identify what prior work has *not* done.
- **Inputs:** Retrieved abstracts + evidence IDs; proposal; similarity results.
- **Processing:**
  - Builds an LLM prompt containing the retrieved abstracts and their
    evidence IDs (retrieval-augmented generation).
  - Asks for **3–5 gaps**, each citing evidence IDs and labelled
    **explicit** (a source states the limitation/future work) or
    **inferred** (reasoned across sources).
  - **Validates** every cited ID against the retrieved set; citations that
    do not resolve are rejected/repaired, not displayed as evidence.
- **Outputs:** 3–5 evidence-linked gaps with explicit/inferred labels.

### 5. Technology Recommendation Agent (RAG)

- **Responsibility:** Recommend a defensible technology stack.
- **Inputs:** Retrieved evidence, gaps, proposal constraints.
- **Processing:** Same RAG pattern — evidence + IDs in context, recommendations
  must cite evidence IDs and give rationale; IDs validated as above.
  Generation uses the local Ollama chat model (`POST /api/chat`,
  `format=json` for structured output); if Ollama is unavailable, a
  labelled rule-based fallback runs.
- **Outputs:** Technology recommendations with rationale and evidence links.

### 6. Knowledge Graph Builder (NetworkX)

- **Responsibility:** Make relationships inspectable.
- **Inputs:** Proposal, papers, gaps, technologies.
- **Processing:** Builds a NetworkX graph — nodes for proposal / papers /
  gaps / technologies, edges for *cites / supports / addresses / uses*
  relationships derived from the validated agent outputs.
- **Outputs:** Nodes + edges JSON for `GET /api/analysis/{id}/graph`,
  rendered interactively with React Flow.

### 7. Report Consolidator

- **Responsibility:** One coherent, honest final report.
- **Inputs:** All agent outputs.
- **Processing:** Assembles summary, papers, similarity, gaps,
  recommendations, and graph references; preserves evidence IDs,
  explicit/inferred labels, cached/live flags, and illustrative-data labels;
  persists to SQLite for history.
- **Outputs:** Final report via `GET /api/analysis/{id}`; history entry via
  `GET /api/history`.

## Data & persistence

- **SQLite + SQLAlchemy** stores analyses, retrieved papers, agent outputs,
  and the literature cache under `backend/data/` (git-ignored).
- **FAISS index / embeddings** are derived data, stored under
  `backend/data/` and git-ignored; they can be rebuilt by re-running.
- **Secrets** live only in `backend/.env` (git-ignored).

## API surface

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Health check |
| POST | `/api/analyze` | Submit project, returns analysis ID |
| GET | `/api/analysis/{id}/status` | Poll progress |
| GET | `/api/analysis/{id}` | Full report |
| GET | `/api/history` | Past analyses |
| GET | `/api/analysis/{id}/papers` | Retrieved papers |
| GET | `/api/analysis/{id}/similarity` | Top-5 similarity |
| GET | `/api/analysis/{id}/gaps` | Evidence-linked gaps |
| GET | `/api/analysis/{id}/recommendations` | Technology recommendations |
| GET | `/api/analysis/{id}/graph` | Knowledge-graph nodes/edges |

## Design decisions & trade-offs

- **OpenAlex primary, Crossref fallback:** OpenAlex provides abstracts
  (inverted index) and rich metadata for free; Crossref is a dependable
  metadata fallback. Neither needs a paid key.
- **Local Ollama for generation + embeddings:** runs entirely on the
  student's laptop, no API keys, no quotas, no hosting/sharing needed.
  Defaults are the exact models already installed on the target laptop
  (chat `qwen2.5:3b`, embedding `nomic-embed-text:latest`), so no model
  download is needed; names remain configurable in `.env`, with
  auto-detection from `GET /api/tags` as a safety net. Trade-off: the
  small 3B chat model is fast/light on CPU but produces simpler answers
  than a large cloud model, and the first call includes model loading.
- **FAISS with NumPy fallback:** FAISS CPU is fast and standard; the NumPy
  path guarantees the demo still runs if FAISS wheels are unavailable on a
  given Windows/Python combination. Same normalized inner-product maths.
- **SQLite:** zero-setup persistence appropriate for a single-user
  dissertation prototype; no database server to install.
- **Async analysis + polling:** literature + LLM calls take seconds; polling
  keeps the UI responsive and the status honest.
