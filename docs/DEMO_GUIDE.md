# Demo Guide — ProjectDNA

**Student:** Gondu Chaitanya Pavan · M.Tech Dissertation, Mid Review 1

Demo scenario: **AI-Powered Crop Disease Detection Using Deep Learning**

> This is an *illustrative demo input* chosen because it is a common,
> well-published project area with plenty of real literature to retrieve. It
> is not a claim that ProjectDNA (or the student) built a crop-disease
> system. Papers, similarity scores, gaps, and recommendations shown during
> the demo are whatever the live/cached run actually produces — do not
> pre-state expected scores or paper counts beyond the 10–20 retrieval range.

## Before the demo (checklist)

- [ ] `setup.bat` has been run; Ollama is running with `qwen2.5:3b` +
      `nomic-embed-text:latest` (already installed; check active models at
      http://localhost:8000/api/health — see
      [OLLAMA_SETUP.md](OLLAMA_SETUP.md)). Warm up the chat model with one
      rehearsal run so the demo does not wait on model loading.
- [ ] Internet connection tested (needed only for OpenAlex/Crossref paper retrieval; LLM + embeddings are local).
- [ ] One full rehearsal run completed; its report is in **History** as a
      backup. If you present the rehearsal result, say it is cached/history —
      cached ≠ live.
- [ ] Browser open at http://localhost:5173 via `run.bat`; backend health
      checked at http://localhost:8000/api/health.
- [ ] Screenshots of a completed report kept as an offline fallback.
- [ ] No secrets visible anywhere on screen (close `.env`, terminals showing
      secrets).

## Demo input

**Title**

```
AI-Powered Crop Disease Detection Using Deep Learning
```

**Description** (paste as-is, or adapt live)

```
A system that detects crop leaf diseases from smartphone images using deep
learning. Farmers upload a leaf photo and receive the predicted disease,
confidence, and basic treatment guidance. The project aims to work with
limited labelled data, handle images taken in real field conditions, and
provide results in a form usable by non-technical users.
```

## Step-by-step script (~8–10 minutes)

1. **Frame the problem (1 min).** "Before building a project, a student must
   check prior work, overlap, gaps, and suitable technology. ProjectDNA
   automates that with agents grounded in real retrieved papers — every
   claim cites evidence."
2. **Submit (30 s).** Paste the title + description, submit. Point out the
   analysis ID and live status polling (pending → running).
3. **Research Agent — papers (2 min).** Open the papers view. Show 10–20 real
   papers from OpenAlex (source labelled; Crossref only if fallback
   triggered), reconstructed abstracts, year/venue/DOI links, evidence IDs
   (E1, E2, …). State whether this run is live or cached.
4. **Similarity Agent (1–2 min).** Show the top 5 of the 40 *labelled
   illustrative* example projects with computed scores and chart. Say
   explicitly: "These examples are illustrative sample data, not our
   institution's database; scores are from local Ollama embeddings ranked by
   FAISS/NumPy cosine." Do not interpret a score as an official novelty
   verdict.
5. **Gap Analysis (2 min).** Show 3–5 gaps. For one gap, click/trace its
   evidence IDs back to the papers. Explain *explicit* (source states it)
   vs *inferred* (reasoned across sources), and that cited IDs are
   mechanically validated — the model cannot cite a paper that was not
   retrieved.
6. **Technology Recommendations (1 min).** Show recommendations with
   rationale and evidence links; note they are grounded in the retrieved
   literature, not generic advice.
7. **Knowledge Graph (1 min).** Open the React Flow graph; drag/zoom; trace
   proposal → papers → gaps → technologies.
8. **History + honesty close (1 min).** Show the analysis persisted in
   History. Close with Mid Review 1 scope (~60%), limitations
   (abstract-level RAG, illustrative corpus, no comparative evaluation yet),
   and Mid Review 2 plan (Graph RAG, hybrid retrieval, reranking,
   cross-paper gaps, citation network, PDF export, comparative evaluation).

## Likely questions — honest answers

- *"Are these real papers?"* — Yes, retrieved live from OpenAlex (Crossref
  fallback), with DOI links; or labelled cached if served from cache.
- *"Is the similarity corpus your college's projects?"* — No, 40 labelled
  illustrative examples for Mid Review 1; a real corpus is future work.
- *"Can the LLM hallucinate citations?"* — It can try; cited evidence IDs are
  validated against the retrieved set and invalid ones are not shown as
  evidence. Relevance still needs human judgement.
- *"What does it cost to run?"* — Nothing: Ollama models run locally on
  this laptop, OpenAlex/Crossref are free, no GPU/Docker/API keys.
- *"Accuracy?"* — No comparative evaluation yet; planned for Mid Review 2.
  No accuracy figure is claimed at Mid Review 1.

## If something fails live

- **Ollama/model error or very slow:** check `/api/health`; if needed switch
  to the rehearsal report in History and say plainly that it is the earlier
  cached run.
- **No internet:** present History + screenshots; do not simulate a live run.
- **Backend down:** check the backend terminal window and
  http://localhost:8000/api/health; see
  [TROUBLESHOOTING.md](TROUBLESHOOTING.md).
- Never edit numbers, papers, or scores on screen to "fix" a demo.
