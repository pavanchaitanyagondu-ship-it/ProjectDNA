# Mid Review 1 Report — ProjectDNA

**Project:** ProjectDNA — Agentic AI Research Intelligence Platform
**Student:** Gondu Chaitanya Pavan
**Stage:** M.Tech Dissertation, Mid Review 1 (~60% scope)

> Honesty note: this report describes what is implemented for Mid Review 1.
> Anything not yet executed or evaluated is stated as such. Sample/
> illustrative data is labelled, cached results are labelled cached, and no
> papers, scores, or results are fabricated. Test status lives in
> [TEST_RESULTS.md](TEST_RESULTS.md).

## 1. Problem and motivation

Students and researchers proposing a project must answer: *Has this been done
before? How similar is it to prior work? Where are the gaps? What technology
stack does the evidence support?* Doing this manually means searching
multiple databases, reading dozens of abstracts, and assembling an argument —
slow, inconsistent, and hard to audit. Generic chatbots answer fluently but
invent citations.

ProjectDNA addresses this with an agentic, retrieval-grounded pipeline: real
papers are retrieved first, and every downstream claim (gaps,
recommendations) must cite validated evidence IDs from that retrieved set.

## 2. Objectives (overall dissertation)

1. Retrieve relevant, real literature for a proposed project automatically.
2. Quantify similarity against prior/example projects semantically.
3. Identify evidence-linked research gaps (explicit vs inferred).
4. Recommend technologies grounded in retrieved evidence.
5. Present relationships as an inspectable knowledge graph and a
   consolidated report.
6. Run entirely locally (Ollama models on the student's laptop, no GPU,
   no API keys), so it is reproducible without cloud services.

## 3. Scope completed for Mid Review 1 (~60%)

| Area | Status at Mid Review 1 |
|---|---|
| Project submission + async analysis + status polling | Implemented |
| Research Agent: OpenAlex primary, Crossref fallback, 10–20 papers, abstract reconstruction from inverted index, dedupe, cache | Implemented |
| Similarity Agent: local Ollama embeddings, FAISS CPU (NumPy cosine fallback), top 5 vs 40 labelled illustrative examples | Implemented |
| Gap Analysis Agent: 3–5 evidence-linked gaps, explicit vs inferred, citation validation | Implemented |
| Technology Recommendation Agent: evidence-linked, validated citations | Implemented |
| NetworkX knowledge graph + React Flow visualisation | Implemented |
| Report Consolidator + SQLite history | Implemented |
| React/Vite/Tailwind frontend (Axios, Lucide, Recharts) | Implemented |
| Backend tests F01–F08, A01–A03, I01–I03 | 14/14 passed (mocked) on 2026-12-18 (cloud edition) and re-verified in the local Ollama edition on 2026-12-19 (18/18 incl. Ollama unit tests, mocked); live Ollama run on the target laptop still Pending — see [TEST_RESULTS.md](TEST_RESULTS.md) |
| Graph RAG, hybrid retrieval, reranking, cross-paper gap analysis, citation network, PDF export, comparative evaluation | **Mid Review 2** — not in this scope, see [MID_REVIEW_2_ROADMAP.md](MID_REVIEW_2_ROADMAP.md) |

The ~60% figure refers to the overall dissertation plan: the complete
end-to-end pipeline works at Mid Review 1; the remaining ~40% is the
Mid Review 2 retrieval/evaluation depth listed above.

## 4. Week-by-week mapping (Weeks 1–8)

| Week | Focus | Deliverable |
|---|---|---|
| 1 | Problem definition, literature survey of research-intelligence / RAG / agentic systems, scope freeze for Mid Review 1 vs 2 | Problem statement, objectives, scope split |
| 2 | Technology selection under free/no-GPU constraints: OpenAlex/Crossref, local Ollama generation+embeddings, LangGraph, FastAPI, React; architecture design | Architecture diagrams ([ARCHITECTURE.md](ARCHITECTURE.md)), stack decisions |
| 3 | Backend skeleton: FastAPI app, Pydantic schemas, SQLite/SQLAlchemy, health + analyze + status endpoints, `.env` configuration | Running backend, `GET /api/health` |
| 4 | Research Agent: OpenAlex search, inverted-index abstract reconstruction, dedupe, evidence IDs, cache; Crossref fallback | Papers endpoint returning real retrieved papers |
| 5 | Similarity Agent: local Ollama embeddings (`/api/embed`), normalization, FAISS CPU inner-product + NumPy fallback, 40 labelled illustrative examples, top 5 | Similarity endpoint with computed scores |
| 6 | Gap Analysis + Technology Recommendation agents: RAG prompts with abstracts + evidence IDs, explicit/inferred labelling, citation validation; LangGraph orchestration of full pipeline | Gaps + recommendations endpoints |
| 7 | Knowledge graph (NetworkX), Report Consolidator, history; frontend: submission, polling, report views, React Flow graph, Recharts | End-to-end demoable application |
| 8 | Testing (F01–F08, A01–A03, I01–I03; mocked vs live distinguished), documentation, demo preparation, Mid Review 1 report | [TEST_RESULTS.md](TEST_RESULTS.md), docs set, demo guide |

## 5. System summary

User submits title + description → LangGraph Orchestrator → Research Agent
(OpenAlex → Crossref fallback) → Similarity Agent (Ollama embeddings, FAISS/
NumPy, top 5) → Gap Analysis Agent (RAG, 3–5 gaps) → Technology
Recommendation Agent (RAG) → NetworkX Knowledge Graph → Report Consolidator.
Full diagrams and per-agent inputs/processing/outputs:
[ARCHITECTURE.md](ARCHITECTURE.md).

Stack: React/Vite/Tailwind/Axios/Lucide/React Flow/Recharts; Python 3.12
FastAPI/Uvicorn/Pydantic/HTTPX/LangGraph/python-dotenv; local Ollama
models (default chat `qwen2.5:3b`, embedding `nomic-embed-text:latest`,
the exact models already installed on the target laptop, so no model
pull is needed; configurable via `.env`, auto-detection as safety net);
SQLite+SQLAlchemy; NetworkX. No cloud LLM/API keys/GPU/Docker/paid APIs;
internet only for paper retrieval.

## 6. What works (demonstrable)

- End-to-end analysis from submission to consolidated report, with live
  status polling.
- Real literature retrieval with reconstructed abstracts, deduplication,
  evidence IDs, and labelled caching.
- Semantic similarity ranking with actual computed scores and the method
  (FAISS vs NumPy fallback) stated.
- Gaps and recommendations that cite validated evidence IDs, with
  explicit/inferred distinction.
- Interactive knowledge graph and charts; persisted history.
- Demo scenario: "AI-Powered Crop Disease Detection Using Deep Learning"
  (illustrative input — see [DEMO_GUIDE.md](DEMO_GUIDE.md)).

## 7. Limitations (stated plainly)

- **Illustrative similarity corpus:** the 40 example projects are labelled
  illustrative samples, not a real institutional database; similarity is
  therefore indicative, not an official plagiarism/novelty verdict.
- **Abstract-level RAG:** grounding uses titles/abstracts/metadata, not
  full-text PDFs; gaps are limited by what abstracts state.
- **Single-query retrieval:** one search formulation per analysis; no hybrid
  (keyword+vector) retrieval or reranking yet (Mid Review 2).
- **Local-model dependence:** generation uses the small local
  `qwen2.5:3b` (fast/light on laptop CPU) with `nomic-embed-text:latest`
  embeddings — both already installed on the target laptop. A 3B model
  produces simpler summaries/gaps than a large cloud model, and the
  first call includes model-loading time. Labelled
  fallbacks keep the pipeline running if Ollama is unavailable.
- **LLM judgement:** explicit/inferred labelling and gap quality depend on
  the generation model; citation *existence* is validated mechanically, but
  citation *relevance* still needs human judgement.
- **No comparative evaluation yet:** no benchmarked comparison against
  baselines at Mid Review 1; planned for Mid Review 2. No accuracy figures
  are claimed here.
- **Single-user prototype:** SQLite, no authentication/multi-tenancy.

## 8. Risks and mitigations

| Risk | Mitigation |
|---|---|
| Local model missing/changed | Model names in `.env` + auto-detection from `ollama list`; verify active models at `/api/health` before demo |
| OpenAlex outage / sparse results | Crossref fallback; cached results labelled cached |
| FAISS wheel unavailable on demo machine | Documented NumPy cosine fallback, same maths |
| LLM cites non-existent evidence | Mechanical validation of cited IDs against retrieved set |
| Slow local generation during live demo | Pre-run demo once to warm the model (cache), keep screenshots/history as backup, label cached vs live honestly |

## 9. Conclusion

Mid Review 1 delivers a working end-to-end agentic RAG pipeline (~60% of the
dissertation scope) that retrieves real evidence and links every analytical
claim back to it. Mid Review 2 deepens retrieval (Graph RAG, hybrid search,
reranking), analysis (cross-paper gaps, citation network), output (PDF
export), and — critically — evaluation (comparative study). See
[MID_REVIEW_2_ROADMAP.md](MID_REVIEW_2_ROADMAP.md).
