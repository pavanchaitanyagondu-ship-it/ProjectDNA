"""ProjectDNA tests F01-F08, A01-A03, I01-I03 (local Ollama edition).
All external services are MOCKED here (repeatable, no network): paper
retrieval is stubbed and Ollama points at an unreachable local port, so
the labelled fallbacks run. Extra unit tests mock the Ollama HTTP API
(/api/tags, /api/chat, /api/embed, /api/embeddings) directly.
Live validation on the target laptop is documented in docs/TEST_RESULTS.md."""
import os
import tempfile
import time

_tmp = tempfile.mkdtemp()
os.environ["DATA_DIR"] = _tmp
# Point Ollama at a dead local port: unreachable -> labelled fallbacks.
os.environ["OLLAMA_BASE_URL"] = "http://127.0.0.1:9"

import pytest
from fastapi.testclient import TestClient
from app.main import app
from app.services import openalex_service
from app.agents import research_agent

MOCK_PAPERS = [
    {"openalex_id": "https://openalex.org/W1", "title": "Deep Learning for Crop Disease Detection from Leaf Images",
     "authors": ["A. Rao", "B. Lee"], "year": 2024, "doi": "10.1000/mock.1",
     "source_url": "https://doi.org/10.1000/mock.1",
     "abstract": "Convolutional neural networks classify crop leaf diseases from images. "
                 "Dataset limitations and field generalization remain open problems for mobile deployment.",
     "citation_count": 42, "topics": ["Plant pathology", "Deep learning"],
     "open_access": "open access", "source": "openalex-live"},
    {"openalex_id": "https://openalex.org/W2", "title": "Lightweight Models for Plant Disease Recognition on Mobile Devices",
     "authors": ["C. Kim"], "year": 2023, "doi": "10.1000/mock.2",
     "source_url": "https://doi.org/10.1000/mock.2",
     "abstract": "Lightweight efficient models enable low-cost mobile deployment of plant disease "
                 "recognition under varying lighting conditions.",
     "citation_count": 17, "topics": ["Edge AI"], "open_access": "open access",
     "source": "openalex-live"},
]

SAMPLE = {"title": "AI-Powered Crop Disease Detection Using Deep Learning",
          "description": "Develop an intelligent application that identifies crop diseases "
                         "from plant leaf images using deep learning and provides suitable "
                         "recommendations for farmers. The system should support low-cost "
                         "mobile deployment and handle varying lighting conditions.",
          "domain": "Agriculture", "preferred_technologies": "", "constraints": "low-cost mobile"}


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setattr(openalex_service, "search_papers",
                        lambda q, limit=15: [dict(p) for p in MOCK_PAPERS])
    with TestClient(app) as c:
        yield c


def run_analysis(client, payload=SAMPLE):
    r = client.post("/api/analyze", json=payload)
    assert r.status_code == 202, r.text
    wid = r.json()["workflow_id"]
    for _ in range(100):
        st = client.get(f"/api/analysis/{wid}/status").json()
        if st["status"] in ("completed", "partial", "failed"):
            break
        time.sleep(0.1)
    return wid, client.get(f"/api/analysis/{wid}").json()


def test_f01_valid_idea_initializes_workflow(client):
    wid, report = run_analysis(client)
    assert report["status"] in ("completed", "partial")
    assert len(report["agent_status"]) == 6


def test_f02_empty_description_validation_error(client):
    r = client.post("/api/analyze", json={"title": "Valid Title Here", "description": "  "})
    assert r.status_code == 422


def test_f03_research_search_returns_records_with_sources(client):
    _, report = run_analysis(client)
    assert report["papers"]
    assert all(p["source"] and p["source_url"] for p in report["papers"])


def test_f04_similarity_returns_ranked_results(client):
    _, report = run_analysis(client)
    scores = [s["score"] for s in report["similarity"]]
    assert scores and scores == sorted(scores, reverse=True)
    assert all(s["record_type"] in ("paper", "example_project") for s in report["similarity"])


def test_f05_gap_analysis_evidence_linked(client):
    _, report = run_analysis(client)
    paper_ids = {p["id"] for p in report["papers"]}
    assert report["gaps"]
    assert all(set(g["supporting_paper_ids"]) <= paper_ids for g in report["gaps"])


def test_f06_technology_recommendations_reasoned(client):
    _, report = run_analysis(client)
    assert report["recommendations"]
    assert all(r["name"] and r["justification"] for r in report["recommendations"])


def test_f07_report_consolidates_outputs(client):
    wid, report = run_analysis(client)
    for key in ("papers", "similarity", "gaps", "recommendations", "graph"):
        assert report[key]
    assert client.get(f"/api/analysis/{wid}/graph").json()["graph"]["nodes"]
    assert client.get("/api/history").json()["items"]


def test_f08_ambiguous_input_controlled(client):
    payload = dict(SAMPLE, title="AI Thing",
                   description="Build something intelligent with AI for users everywhere somehow.")
    _, report = run_analysis(client, payload)
    assert report["status"] in ("completed", "partial", "failed")  # controlled, no crash


def test_a01_relevant_query_retrieves_relevant_records(client):
    queries = research_agent.generate_queries(SAMPLE["title"], SAMPLE["description"], "Agriculture")
    assert queries and any("crop" in q or "disease" in q or "leaf" in q for q in queries)


def test_a02_equivalent_descriptions_related_results(client):
    _, r1 = run_analysis(client)
    alt = dict(SAMPLE, description="An app that detects diseases in crop leaves from photos "
                                   "using deep learning, giving farmers recommendations, "
                                   "running cheaply on mobile phones in varied light.")
    _, r2 = run_analysis(client, alt)
    t1 = {s["title"] for s in r1["similarity"]}
    t2 = {s["title"] for s in r2["similarity"]}
    assert t1 & t2  # overlapping related records


def test_a03_unrelated_description_lower_relevance(client):
    _, crop = run_analysis(client)
    other = {"title": "Phishing URL Detection System",
             "description": "Classify malicious phishing websites from URL lexical features "
                            "and page content to warn browser users in real time.",
             "domain": "Cybersecurity", "preferred_technologies": "", "constraints": ""}
    _, phish = run_analysis(client, other)
    crop_top = crop["similarity"][0]["title"].lower()
    phish_titles = " ".join(s["title"].lower() for s in phish["similarity"])
    assert "phishing" in phish_titles or "malware" in phish_titles
    assert "crop" in crop_top or "leaf" in crop_top or "plant" in crop_top


def test_i01_research_api_unavailable(client, monkeypatch):
    def boom(q, limit=15):
        raise openalex_service.ResearchUnavailable("mocked outage")
    monkeypatch.setattr(openalex_service, "search_papers", boom)
    _, report = run_analysis(client)
    assert report["status"] == "partial"  # partial results, controlled failure
    assert report["errors"]


def test_i02_llm_unavailable_fallbacks(client):
    # Ollama unreachable in test env: heuristic gaps + rule-based tech +
    # extractive summaries + labelled lexical similarity; health says so.
    _, report = run_analysis(client)
    assert report["gaps"] and report["recommendations"]
    assert "lexical" in report["similarity_note"]
    health = client.get("/api/health").json()
    assert health["ollama"]["reachable"] is False
    assert health["ollama"]["active_chat_model"] is None
    assert health["ollama"]["active_embed_model"] is None


def test_i03_vector_index_unavailable(monkeypatch, tmp_path):
    from app.services.vector_store import VectorStore
    import app.services.vector_store as vs
    monkeypatch.setattr(vs, "INDEX_DIR", tmp_path)
    assert VectorStore.load("any-model") is None  # missing index handled
    store = VectorStore("m").build([[1.0, 0.0], [0.0, 1.0]],
                                   [{"title": "a"}, {"title": "b"}])
    hits = store.search([1.0, 0.0], top_k=1)  # NumPy/FAISS path still works
    assert hits[0]["metadata"]["title"] == "a"


# --- Ollama HTTP unit tests (mocked; not part of F/A/I definitions) ---

class _FakeResponse:
    def __init__(self, payload, status_code=200):
        self._payload = payload
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise RuntimeError(f"HTTP {self.status_code}")

    def json(self):
        return self._payload


def _reset_ollama_cache():
    from app.services import ollama_service
    ollama_service._cache.update(at=0.0, status=None)
    return ollama_service


def test_ollama_autodetect_picks_installed_models(monkeypatch):
    ollama_service = _reset_ollama_cache()
    # Exact models installed on the target laptop (`ollama list`).
    installed = ["nomic-embed-text:latest", "qwen2.5:3b"]
    monkeypatch.setattr(
        ollama_service.httpx, "get",
        lambda url, timeout=None: _FakeResponse(
            {"models": [{"name": n} for n in installed]}))
    status = ollama_service.resolve(force_refresh=True)
    # Defaults are exactly his models, so they are used directly.
    assert status["configured_chat_model"] == "qwen2.5:3b"
    assert status["configured_embed_model"] == "nomic-embed-text:latest"
    assert status["reachable"] is True
    assert status["active_chat_model"] == "qwen2.5:3b"
    assert status["active_embed_model"] == "nomic-embed-text:latest"
    assert status["installed_models"] == installed
    _reset_ollama_cache()


def test_ollama_never_crosses_chat_and_embed_roles(monkeypatch):
    ollama_service = _reset_ollama_cache()
    monkeypatch.setattr(
        ollama_service.httpx, "get",
        lambda url, timeout=None: _FakeResponse(
            {"models": [{"name": "nomic-embed-text:latest"}]}))
    status = ollama_service.resolve(force_refresh=True)
    assert status["active_chat_model"] is None  # embed model never used for chat
    assert status["active_embed_model"] == "nomic-embed-text:latest"
    _reset_ollama_cache()


def test_ollama_chat_json_mode_and_array_unwrap(monkeypatch):
    from app.services import llm_service
    ollama_service = _reset_ollama_cache()
    monkeypatch.setattr(
        ollama_service.httpx, "get",
        lambda url, timeout=None: _FakeResponse(
            {"models": [{"name": "qwen2.5:3b"}]}))
    seen = {}

    def fake_post(url, json=None, timeout=None):
        seen.update(url=url, payload=json)
        return _FakeResponse(
            {"message": {"content": '{"queries": ["crop disease leaf"]}'}})

    monkeypatch.setattr(llm_service.httpx, "post", fake_post)
    out = llm_service.generate_json("Return a JSON array of strings.")
    assert out == ["crop disease leaf"]  # wrapped array unwrapped
    assert seen["url"].endswith("/api/chat")
    assert seen["payload"]["format"] == "json"
    assert seen["payload"]["stream"] is False
    assert seen["payload"]["model"] == "qwen2.5:3b"
    assert seen["payload"]["options"] == {
        "temperature": 0.2, "num_ctx": 8192, "num_predict": 2048}
    _reset_ollama_cache()


def test_ollama_embed_batch_and_legacy_shapes(monkeypatch):
    from app.services import embedding_service
    # Newer /api/embed batch shape: {"embeddings": [[...], [...]]}
    monkeypatch.setattr(
        embedding_service.httpx, "post",
        lambda url, json=None, timeout=None: _FakeResponse(
            {"embeddings": [[3.0, 4.0], [0.0, 2.0]]}))
    vecs = embedding_service._ollama_embed("nomic-embed-text:latest", ["a", "b"])
    assert vecs[0] == [0.6, 0.8] and vecs[1] == [0.0, 1.0]  # normalized

    # Older Ollama: /api/embed 404 -> /api/embeddings {"embedding": [...]}
    def legacy_post(url, json=None, timeout=None):
        if url.endswith("/api/embed"):
            return _FakeResponse({}, status_code=404)
        return _FakeResponse({"embedding": [1.0, 0.0]})

    monkeypatch.setattr(embedding_service.httpx, "post", legacy_post)
    vecs = embedding_service._ollama_embed("nomic-embed-text:latest", ["a"])
    assert vecs == [[1.0, 0.0]]
