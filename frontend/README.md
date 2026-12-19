# ProjectDNA — Frontend

React + Vite + Tailwind CSS dashboard for ProjectDNA (M.Tech dissertation, Mid Review 1):
research-gap and novelty analysis of a proposed project against published literature.

## Run

```bash
npm install
npm run dev      # http://localhost:5173
npm run build    # production build into dist/
```

The backend must be running separately. The API base URL defaults to
`http://localhost:8000` and can be overridden with `VITE_API_BASE_URL`
(see `.env.example`). No API keys are used or stored in the frontend.

## Pages

- `/` Dashboard — intro, stats computed from history, previous analyses, workflow overview
- `/new` New Analysis — validated form with a sample-project loader
- `/analysis/:id/execution` Agent Execution — real backend agent statuses, polled every 2s
- `/analysis/:id/results` Research Results — paper cards with DOI/source links and live/cached badges
- `/analysis/:id/similarity` Similarity — ranked scores (conceptual overlap, not plagiarism %)
- `/analysis/:id/gaps` Research Gaps — evidence-linked gaps, explicit/inferred badges
- `/analysis/:id/recommendations` Technology recommendations grouped by category
- `/analysis/:id/graph` Knowledge Graph — React Flow, colour by node type, dashed inferred edges
- `/history` History — reopen previous analyses

Illustrative example-project records and cached/sample data are labelled in the UI,
including the backend `data_notice` shown on every results page.
