"""Research source service: OpenAlex primary, Crossref metadata fallback.
Timeouts, bounded retries, DB response cache with TTL. Live vs cached is
labelled on every record. Nothing is fabricated: missing fields stay empty."""
import hashlib
import json
import re
import time
from datetime import datetime, timezone, timedelta
import httpx
from app import config
from app.database.db import get_session
from app.database.models import ApiCache


class ResearchUnavailable(Exception):
    pass


def reconstruct_abstract(inverted_index) -> str:
    if not inverted_index:
        return ""
    positions = {}
    for word, idxs in inverted_index.items():
        for i in idxs:
            positions[i] = word
    return " ".join(positions[i] for i in sorted(positions))


def _cache_get(key):
    with get_session() as s:
        row = s.get(ApiCache, key)
        if not row:
            return None
        created = row.created_at
        if created.tzinfo is None:
            created = created.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) - created > timedelta(hours=config.CACHE_TTL_HOURS):
            s.delete(row)
            s.commit()
            return None
        return json.loads(row.payload_json)


def _cache_put(key, payload):
    with get_session() as s:
        s.merge(ApiCache(cache_key=key, payload_json=json.dumps(payload)))
        s.commit()


def _get_json(url, params):
    last = None
    for attempt in range(3):
        try:
            r = httpx.get(url, params=params, timeout=config.REQUEST_TIMEOUT,
                          headers={"User-Agent": "ProjectDNA/1.0 (academic research tool)"})
            if r.status_code == 429:
                last = "429 rate limited"
                time.sleep(2 * (attempt + 1))
                continue
            r.raise_for_status()
            return r.json()
        except httpx.HTTPError as e:
            last = str(e)
            time.sleep(1 * (attempt + 1))
    raise ResearchUnavailable(f"Research API unavailable after retries: {last}")


def _normalize_openalex(work, source_label):
    authors = []
    for a in work.get("authorships", []) or []:
        name = (a.get("author") or {}).get("display_name")
        if name:
            authors.append(name)
    topics = [t.get("display_name") for t in (work.get("topics") or [])[:5] if t.get("display_name")]
    oa = work.get("open_access") or {}
    doi = work.get("doi") or ""
    return {
        "openalex_id": work.get("id", ""),
        "title": work.get("display_name") or work.get("title") or "",
        "authors": authors,
        "year": work.get("publication_year"),
        "doi": doi.replace("https://doi.org/", "") if doi else "",
        "source_url": doi or work.get("id", ""),
        "abstract": reconstruct_abstract(work.get("abstract_inverted_index")),
        "citation_count": work.get("cited_by_count", 0),
        "topics": topics,
        "open_access": "open access" if oa.get("is_oa") else "not marked open access",
        "source": source_label,
    }


def _normalize_crossref(item, source_label):
    authors = [" ".join(filter(None, [a.get("given"), a.get("family")]))
               for a in item.get("author", []) or []]
    year = None
    try:
        year = item["published"]["date-parts"][0][0]
    except Exception:  # noqa: BLE001
        pass
    abstract = re.sub(r"<[^>]+>", " ", item.get("abstract", "") or "").strip()
    doi = item.get("DOI", "")
    return {
        "openalex_id": "",
        "title": (item.get("title") or [""])[0],
        "authors": [a for a in authors if a],
        "year": year,
        "doi": doi,
        "source_url": f"https://doi.org/{doi}" if doi else item.get("URL", ""),
        "abstract": abstract,
        "citation_count": item.get("is-referenced-by-count", 0),
        "topics": item.get("subject", [])[:5],
        "open_access": "unknown (Crossref metadata)",
        "source": source_label,
    }


def search_papers(query: str, limit: int = 15):
    """Return normalized paper dicts. OpenAlex first; Crossref fallback."""
    cache_key = hashlib.sha256(f"search:{query}:{limit}".encode()).hexdigest()
    cached = _cache_get(cache_key)
    if cached is not None:
        for p in cached:
            p["source"] = p["source"].replace("-live", "-cache")
        return cached
    papers = []
    try:
        params = {"search": query, "per-page": limit,
                  "select": "id,display_name,title,authorships,publication_year,doi,"
                            "abstract_inverted_index,cited_by_count,topics,open_access"}
        if config.OPENALEX_MAILTO:
            params["mailto"] = config.OPENALEX_MAILTO
        if config.OPENALEX_API_KEY:
            params["api_key"] = config.OPENALEX_API_KEY
        data = _get_json("https://api.openalex.org/works", params)
        papers = [_normalize_openalex(w, "openalex-live") for w in data.get("results", [])]
    except ResearchUnavailable:
        papers = []
    if not papers:  # Crossref fallback
        params = {"query.bibliographic": query, "rows": limit,
                  "select": "DOI,title,author,published,abstract,is-referenced-by-count,subject,URL"}
        if config.OPENALEX_MAILTO:
            params["mailto"] = config.OPENALEX_MAILTO
        data = _get_json("https://api.crossref.org/works", params)
        papers = [_normalize_crossref(it, "crossref-live")
                  for it in data.get("message", {}).get("items", [])]
    papers = [p for p in papers if p["title"]]
    _cache_put(cache_key, papers)
    return papers
