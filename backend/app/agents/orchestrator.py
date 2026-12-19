"""Orchestrator Agent: real LangGraph StateGraph with explicit shared state,
separate nodes per agent, per-agent status + duration, partial-result support."""
import time
from typing import TypedDict, List, Dict, Any
from langgraph.graph import StateGraph, END
from app.agents import research_agent, similarity_agent, gap_agent, technology_agent
from app.services.graph_service import build_graph
from app.services import embedding_service
from app.services.vector_store import backend_name

AGENT_NAMES = ["Orchestrator Agent", "Research Agent", "Similarity Agent",
               "Gap Analysis Agent", "Technology Recommendation Agent",
               "Knowledge Graph Builder"]


class WorkflowState(TypedDict, total=False):
    workflow_id: str
    title: str
    description: str
    domain: str
    preferred_technologies: str
    constraints: str
    search_queries: List[str]
    papers: List[Dict[str, Any]]
    similarity: List[Dict[str, Any]]
    similarity_note: str
    embedding_model: str
    gaps: List[Dict[str, Any]]
    gap_note: str
    recommendations: List[Dict[str, Any]]
    recommendation_note: str
    graph: Dict[str, Any]
    agent_status: List[Dict[str, Any]]
    errors: List[str]
    report: Dict[str, Any]
    on_status: Any  # callback(agent_status_list) for live polling persistence


def _set_status(state, name, status, duration=None, error=None):
    statuses = [dict(s) for s in state.get("agent_status", [])]
    for s in statuses:
        if s["name"] == name:
            s["status"] = status
            if duration is not None:
                s["duration_seconds"] = round(duration, 3)
            if error:
                s["error"] = error
    cb = state.get("on_status")
    if cb:
        try:
            cb(statuses)
        except Exception:  # noqa: BLE001
            pass
    return statuses


def _node(name, fn):
    def run(state):
        state = dict(state)
        state["agent_status"] = _set_status(state, name, "running")
        start = time.time()
        try:
            updates = fn(state)
            state.update(updates)
            state["agent_status"] = _set_status(state, name, "completed", time.time() - start)
        except Exception as e:  # noqa: BLE001 - partial results: record and continue
            state.setdefault("errors", []).append(f"{name}: {e}")
            state["agent_status"] = _set_status(state, name, "failed", time.time() - start, str(e))
        return state
    return run


def _graph_node(state):
    return {"graph": build_graph(state["title"], state.get("papers", []),
                                 state.get("similarity", []),
                                 state.get("recommendations", []))}


def _consolidate(state):
    papers = state.get("papers", [])
    sources = sorted({p.get("source", "") for p in papers})
    failed = [s["name"] for s in state.get("agent_status", []) if s["status"] == "failed"]
    report = {
        "workflow_id": state["workflow_id"],
        "title": state["title"], "description": state["description"],
        "domain": state.get("domain", ""),
        "status": "partial" if failed or state.get("errors") else "completed",
        "search_queries": state.get("search_queries", []),
        "papers": papers,
        "similarity": state.get("similarity", []),
        "similarity_note": state.get("similarity_note", ""),
        "embedding_model": state.get("embedding_model", embedding_service.active_model()),
        "vector_backend": backend_name(),
        "gaps": state.get("gaps", []), "gap_note": state.get("gap_note", ""),
        "recommendations": state.get("recommendations", []),
        "recommendation_note": state.get("recommendation_note", ""),
        "graph": state.get("graph", {"nodes": [], "edges": []}),
        "agent_status": state.get("agent_status", []),
        "errors": state.get("errors", []),
        "data_notice": (
            f"Paper sources: {', '.join(sources) if sources else 'none retrieved'}. "
            "Cached results are labelled '-cache' and are not live. Example-project "
            "records are illustrative manually-authored dataset entries, not published "
            "projects. Similarity scores are cosine similarities, not plagiarism "
            "percentages or proof of originality."),
    }
    return {"report": report}


def build_workflow():
    g = StateGraph(WorkflowState)
    g.add_node("research", _node("Research Agent", research_agent.run_research))
    g.add_node("similarity", _node("Similarity Agent", similarity_agent.run_similarity))
    g.add_node("gap", _node("Gap Analysis Agent", gap_agent.run_gap_analysis))
    g.add_node("technology", _node("Technology Recommendation Agent", technology_agent.run_technology))
    g.add_node("graph", _node("Knowledge Graph Builder", _graph_node))
    g.add_node("consolidate", _consolidate)
    g.set_entry_point("research")
    g.add_edge("research", "similarity")
    g.add_edge("similarity", "gap")
    g.add_edge("gap", "technology")
    g.add_edge("technology", "graph")
    g.add_edge("graph", "consolidate")
    g.add_edge("consolidate", END)
    return g.compile()


WORKFLOW = build_workflow()


def initial_status():
    return [{"name": n, "status": "pending", "duration_seconds": None, "error": None}
            for n in AGENT_NAMES]


def run_workflow(workflow_id, title, description, domain="",
                 preferred_technologies="", constraints="", on_status=None):
    state = {
        "workflow_id": workflow_id, "title": title, "description": description,
        "domain": domain, "preferred_technologies": preferred_technologies,
        "constraints": constraints, "agent_status": initial_status(),
        "errors": [], "on_status": on_status,
    }
    state["agent_status"] = _set_status(state, "Orchestrator Agent", "running")
    start = time.time()
    final = WORKFLOW.invoke(state)
    final["agent_status"] = _set_status(final, "Orchestrator Agent", "completed",
                                        time.time() - start)
    final["report"]["agent_status"] = final["agent_status"]
    return final["report"]
