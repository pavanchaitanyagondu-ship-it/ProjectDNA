"""Research Agent: query generation + OpenAlex/Crossref retrieval, dedupe,
evidence-grounded summaries (LLM when configured, extractive otherwise)."""
from app import config
from app.agents.common import keywords, extractive_summary, rag_context
from app.services import openalex_service
from app.services.llm_service import generate_json, LLMUnavailable


def generate_queries(title, description, domain):
    try:
        out = generate_json(
            "Generate 1 to 3 concise academic search queries for this project idea. "
            f"Title: {title}\nDomain: {domain}\nDescription: {description}\n"
            'Return a JSON array of strings.')
        queries = [str(q).strip() for q in out if str(q).strip()][:3]
        if queries:
            return queries
    except (LLMUnavailable, Exception):  # noqa: BLE001 - fall back to keywords
        pass
    kw = keywords(f"{title} {description}", 8)
    queries = [" ".join(kw[:5])]
    if len(kw) > 5:
        queries.append(" ".join(kw[3:8]))
    return [q for q in queries if q]


def run_research(state):
    queries = generate_queries(state["title"], state["description"], state.get("domain", ""))
    seen, papers = set(), []
    per_query = max(5, config.MAX_PAPERS // max(1, len(queries)) + 2)
    for q in queries:
        for p in openalex_service.search_papers(q, limit=per_query):
            key = (p.get("doi") or p["title"].lower()).strip()
            if key in seen:
                continue
            seen.add(key)
            papers.append(p)
    papers = papers[:config.MAX_PAPERS]
    for i, p in enumerate(papers, 1):
        p["id"] = f"P{i}"
    # Summaries: LLM grounded in abstracts when available, else extractive.
    summaries = {}
    try:
        out = generate_json(
            "Summarize each paper in 1-2 sentences using ONLY its abstract below. "
            "If no abstract, say so. Do not invent findings.\n\n"
            + rag_context(papers, limit=len(papers), chars=700)
            + '\nReturn JSON object mapping paper id to summary.')
        if isinstance(out, dict):
            summaries = out
    except Exception:  # noqa: BLE001
        summaries = {}
    for p in papers:
        p["summary"] = summaries.get(p["id"]) or extractive_summary(p.get("abstract", ""))
    return {"search_queries": queries, "papers": papers}
