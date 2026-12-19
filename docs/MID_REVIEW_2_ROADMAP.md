# Mid Review 2 Roadmap — ProjectDNA

**Student:** Gondu Chaitanya Pavan · M.Tech Dissertation

Mid Review 1 delivered the end-to-end agentic RAG pipeline (~60% scope).
Mid Review 2 (~40%) deepens retrieval quality, analytical depth, output
options, and — most importantly — evaluation. **Nothing in this document is
implemented yet**; it is a plan. Results will be reported only after they are
actually measured.

## Planned work

### 1. Graph RAG
- Use the NetworkX knowledge graph (proposal–papers–gaps–technologies) as a
  retrieval structure, not just a visualisation: expand context by traversing
  neighbours of initially retrieved papers before gap/recommendation prompts.
- Compare answer grounding (citation validity, coverage) with vs without
  graph expansion.

### 2. Hybrid retrieval
- Combine keyword/BM25-style matching with embedding similarity over retrieved
  abstracts (and the example-project corpus) so exact technical terms are not
  lost to purely semantic search.
- Fuse rankings (e.g. reciprocal rank fusion) with weights recorded in config.

### 3. Reranking
- Add a reranking stage over the 10–20 retrieved papers (cross-encoder-style
  scoring via the local LLM or a lightweight method) before RAG context
  construction; keep the pre/post-rerank order inspectable for evaluation.

### 4. Cross-paper gap analysis
- Move beyond per-paper limitations: cluster papers by approach/dataset/
  metric, detect contradictions and uncovered combinations across papers, and
  label each gap explicit vs inferred with multi-paper evidence links.

### 5. Citation network
- Build a citation graph among retrieved papers (OpenAlex referenced/citing
  works where available), surface influential/bridging papers, and visualise
  in React Flow alongside the knowledge graph.

### 6. PDF export
- Export the consolidated report (papers, similarity, gaps, recommendations,
  graph snapshot, evidence IDs, cached/illustrative labels preserved) as a
  printable PDF for guide/department submission.

### 7. Comparative evaluation
- Define evaluation queries/topics with expected relevant papers and gaps
  (judged manually, protocol documented before running).
- Compare configurations: OpenAlex-only vs +Crossref fallback; vector-only vs
  hybrid; with vs without reranking; with vs without Graph RAG.
- Metrics to report only as measured: retrieval precision/recall on the judged
  set, citation-validity rate, gap evidence coverage, latency, and local-model
  API call counts. No figures are pre-claimed here.
- Include failure cases and limitations, not only successes.

## Indicative sequencing

| Phase | Work | Exit criterion |
|---|---|---|
| 1 | Hybrid retrieval + reranking | Configurable pipeline; before/after rankings inspectable |
| 2 | Citation network + Graph RAG | Graph used in retrieval, visualised |
| 3 | Cross-paper gap analysis | Multi-paper evidence-linked gaps |
| 4 | PDF export | Report exports with labels/evidence intact |
| 5 | Comparative evaluation | Documented protocol, measured results, failure analysis |
| 6 | Dissertation writing, final demo hardening | Submission-ready document + demo |

## Constraints carried forward

- Local-only: Ollama models on the student's laptop; no cloud LLM, API
  keys, GPU, Docker, or paid APIs. Internet only for paper retrieval.
- Model names configurable in `backend/.env` with auto-detection from
  installed models (`ollama list`); record active models with results.
- Honesty rules unchanged: no fabricated papers/scores/results; illustrative
  data labelled; cached ≠ live; unexecuted = Not run/Pending.

## Risks

- Local model/hardware differences during evaluation runs → batch evaluation,
  cache embeddings/retrievals (labelled), record model names + dates with
  every result.
- Judged evaluation set is small (single-student dissertation) → report set
  size and protocol plainly; avoid generalising beyond it.
- Scope creep → PDF export and citation network are cuttable; evaluation is not.
