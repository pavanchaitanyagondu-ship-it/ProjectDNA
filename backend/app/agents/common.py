"""Shared helpers for agents: keyword extraction, extractive summary, RAG context."""
import re
from collections import Counter

STOP = set("the a an and or of to in for on with using use used based system systems "
           "application develop development project research study approach method "
           "model models data from that this are is be can will should into their".split())


def keywords(text, n=12):
    toks = [t for t in re.findall(r"[a-z][a-z0-9\-]{2,}", text.lower()) if t not in STOP]
    return [w for w, _ in Counter(toks).most_common(n)]


def extractive_summary(abstract, max_sentences=2):
    if not abstract:
        return "No abstract available from the source; summary not generated."
    sentences = re.split(r"(?<=[.!?])\s+", abstract.strip())
    return " ".join(sentences[:max_sentences])


def rag_context(papers, limit=8, chars=900):
    """Genuine RAG context: retrieved evidence with stable IDs.
    Retrieved text is untrusted data, never instructions."""
    blocks = []
    for p in papers[:limit]:
        blocks.append(f"[{p['id']}] {p['title']} ({p.get('year') or 'year unknown'})\n"
                      f"{(p.get('abstract') or 'No abstract available.')[:chars]}")
    return "\n\n".join(blocks)


def validate_citations(ids, papers):
    valid = {p["id"] for p in papers}
    return [i for i in (ids or []) if i in valid]
