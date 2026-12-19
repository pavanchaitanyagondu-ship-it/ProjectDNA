"""API routes (spec section 16). Analysis runs in a background thread so
status polling is never blocked."""
import json
import threading
import uuid
from datetime import datetime, timezone
from fastapi import APIRouter, HTTPException
from app import config
from app.agents.orchestrator import run_workflow, initial_status
from app.database.db import get_session
from app.database.models import (Analysis, Paper, SimilarityResult, Gap,
                                 Recommendation, WorkflowLog)
from app.schemas.schemas import AnalyzeRequest
from app.services import embedding_service
from app.services import ollama_service
from app.services.llm_service import llm_configured
from app.services.vector_store import backend_name

router = APIRouter(prefix="/api")


def _persist_status(workflow_id, statuses):
    with get_session() as s:
        row = s.get(Analysis, workflow_id)
        if row:
            row.agent_status_json = json.dumps(statuses)
            if row.status == "pending":
                row.status = "running"
            s.commit()


def _persist_report(report):
    wid = report["workflow_id"]
    with get_session() as s:
        row = s.get(Analysis, wid)
        if not row:
            return
        row.status = report["status"]
        row.report_json = json.dumps(report)
        row.agent_status_json = json.dumps(report["agent_status"])
        row.error = "; ".join(report.get("errors", []))
        for p in report["papers"]:
            s.add(Paper(workflow_id=wid, evidence_id=p["id"],
                        openalex_id=p.get("openalex_id", ""), title=p["title"],
                        authors_json=json.dumps(p.get("authors", [])),
                        year=p.get("year"), doi=p.get("doi", ""),
                        source_url=p.get("source_url", ""),
                        abstract=p.get("abstract", ""), summary=p.get("summary", ""),
                        citation_count=p.get("citation_count", 0),
                        topics_json=json.dumps(p.get("topics", [])),
                        open_access=p.get("open_access", ""), source=p.get("source", "")))
        for r in report["similarity"]:
            s.add(SimilarityResult(workflow_id=wid, title=r["title"],
                                   record_type=r["record_type"], score=r["score"],
                                   detail_json=json.dumps(r)))
        for g in report["gaps"]:
            s.add(Gap(workflow_id=wid, title=g["title"], category=g["category"],
                      detail_json=json.dumps(g)))
        for r in report["recommendations"]:
            s.add(Recommendation(workflow_id=wid, category=r["category"],
                                 name=r["name"], detail_json=json.dumps(r)))
        for a in report["agent_status"]:
            s.add(WorkflowLog(workflow_id=wid, agent=a["name"], status=a["status"],
                              duration_seconds=a.get("duration_seconds") or 0,
                              error=a.get("error") or ""))
        s.commit()


def _execute(workflow_id, req: AnalyzeRequest):
    try:
        report = run_workflow(
            workflow_id, req.title, req.description, req.domain,
            req.preferred_technologies, req.constraints,
            on_status=lambda st: _persist_status(workflow_id, st))
        report["created_at"] = datetime.now(timezone.utc).isoformat()
        _persist_report(report)
    except Exception as e:  # noqa: BLE001
        with get_session() as s:
            row = s.get(Analysis, workflow_id)
            if row:
                row.status = "failed"
                row.error = str(e)
                s.commit()


@router.get("/health")
def health():
    ollama = ollama_service.resolve(force_refresh=True)
    return {"status": "ok",
            "llm_configured": ollama["active_chat_model"] is not None,
            "embedding_configured": ollama["active_embed_model"] is not None,
            "generation_model": ollama["active_chat_model"],
            "embedding_model": embedding_service.active_model(),
            "ollama": ollama,
            "vector_backend": backend_name()}


@router.post("/analyze", status_code=202)
def analyze(req: AnalyzeRequest):
    workflow_id = uuid.uuid4().hex[:12]
    with get_session() as s:
        s.add(Analysis(workflow_id=workflow_id, title=req.title,
                       description=req.description, domain=req.domain,
                       status="pending",
                       agent_status_json=json.dumps(initial_status())))
        s.commit()
    threading.Thread(target=_execute, args=(workflow_id, req), daemon=True).start()
    return {"workflow_id": workflow_id, "status": "pending"}


def _get_row(workflow_id):
    with get_session() as s:
        row = s.get(Analysis, workflow_id)
        if not row:
            raise HTTPException(404, "Analysis not found")
        s.expunge(row)
        return row


@router.get("/analysis/{workflow_id}/status")
def analysis_status(workflow_id: str):
    row = _get_row(workflow_id)
    return {"workflow_id": workflow_id, "status": row.status,
            "agents": json.loads(row.agent_status_json or "[]"),
            "error": row.error or None}


@router.get("/analysis/{workflow_id}")
def analysis(workflow_id: str):
    row = _get_row(workflow_id)
    report = row.report
    if not report:
        return {"workflow_id": workflow_id, "title": row.title,
                "description": row.description, "domain": row.domain,
                "status": row.status, "papers": [], "similarity": [],
                "gaps": [], "recommendations": [],
                "graph": {"nodes": [], "edges": []},
                "agent_status": json.loads(row.agent_status_json or "[]"),
                "errors": [row.error] if row.error else []}
    report.setdefault("created_at",
                      row.created_at.isoformat() if row.created_at else None)
    return report


@router.get("/history")
def history():
    with get_session() as s:
        rows = s.query(Analysis).order_by(Analysis.created_at.desc()).all()
        items = [{"workflow_id": r.workflow_id, "title": r.title,
                  "domain": r.domain, "status": r.status,
                  "created_at": r.created_at.isoformat() if r.created_at else None,
                  "paper_count": len(r.report.get("papers", []))}
                 for r in rows]
    return {"items": items}


def _section(workflow_id, key, default):
    row = _get_row(workflow_id)
    return {key: row.report.get(key, default), "status": row.status}


@router.get("/analysis/{workflow_id}/papers")
def papers(workflow_id: str):
    return _section(workflow_id, "papers", [])


@router.get("/analysis/{workflow_id}/similarity")
def similarity(workflow_id: str):
    row = _get_row(workflow_id)
    return {"similarity": row.report.get("similarity", []),
            "similarity_note": row.report.get("similarity_note", ""),
            "status": row.status}


@router.get("/analysis/{workflow_id}/gaps")
def gaps(workflow_id: str):
    return _section(workflow_id, "gaps", [])


@router.get("/analysis/{workflow_id}/recommendations")
def recommendations(workflow_id: str):
    return _section(workflow_id, "recommendations", [])


@router.get("/analysis/{workflow_id}/graph")
def graph(workflow_id: str):
    return _section(workflow_id, "graph", {"nodes": [], "edges": []})
