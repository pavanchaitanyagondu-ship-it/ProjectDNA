"""Similarity Agent: semantic (or labelled lexical fallback) similarity of the
user project against retrieved papers + illustrative example projects.
Scores are cosine similarities, never plagiarism percentages."""
from app.agents.common import keywords
from app.database.db import get_session
from app.database.models import ExampleProject
from app.services import embedding_service
from app.services.vector_store import VectorStore


def _concepts_differences(user_text, other_text):
    u, o = set(keywords(user_text, 20)), set(keywords(other_text, 20))
    common = sorted(u & o)[:8]
    diff = sorted(o - u)[:8]
    return common, diff


def run_similarity(state):
    user_text = f"{state['title']}. {state['description']}"
    records = []
    for p in state.get("papers", []):
        records.append({
            "title": p["title"],
            "description": (p.get("abstract") or p.get("summary") or "")[:600],
            "record_type": "paper",
            "provenance": f"{p['id']} · {p.get('source', '')}" + (f" · DOI {p['doi']}" if p.get("doi") else ""),
        })
    with get_session() as s:
        examples = s.query(ExampleProject).all()
        for e in examples:
            records.append({
                "title": e.title, "description": e.description,
                "record_type": "example_project",
                "provenance": e.provenance,
            })
    texts = [user_text] + [f"{r['title']}. {r['description']}" for r in records]
    vectors, model = embedding_service.embed_texts(texts)
    store = VectorStore(model).build(vectors[1:], records)
    try:
        store.persist()
    except Exception:  # noqa: BLE001 - persistence is best-effort
        pass
    hits = store.search(vectors[0], top_k=5)
    results = []
    for h in hits:
        r = dict(h["metadata"])
        common, diff = _concepts_differences(user_text, f"{r['title']} {r['description']}")
        r.update({"score": round(h["score"], 4),
                  "common_concepts": common, "key_differences": diff})
        results.append(r)
    note = (f"Cosine similarity of local Ollama embeddings ({model})."
            if model != embedding_service.FALLBACK_MODEL
            else "No Ollama embedding model available: scores are lexical token-overlap "
                 "cosine values from the labelled fallback, not semantic embeddings. "
                 "Start Ollama (embedding model nomic-embed-text:latest; "
                 "pull it only if missing) "
                 "for semantic similarity.")
    return {"similarity": results, "embedding_model": model, "similarity_note": note}
