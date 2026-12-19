"""SQLAlchemy models (SQLite, portable)."""
import json
from datetime import datetime, timezone
from sqlalchemy import Column, String, Text, Integer, Float, DateTime, ForeignKey
from sqlalchemy.orm import declarative_base

Base = declarative_base()


def _now():
    return datetime.now(timezone.utc)


class Analysis(Base):
    __tablename__ = "project_analyses"
    workflow_id = Column(String, primary_key=True)
    title = Column(Text, nullable=False)
    description = Column(Text, nullable=False)
    domain = Column(String, default="")
    status = Column(String, default="pending")  # pending|running|completed|partial|failed
    report_json = Column(Text, default="{}")
    agent_status_json = Column(Text, default="[]")
    error = Column(Text, default="")
    created_at = Column(DateTime, default=_now)

    @property
    def report(self):
        return json.loads(self.report_json or "{}")


class Paper(Base):
    __tablename__ = "research_papers"
    id = Column(Integer, primary_key=True, autoincrement=True)
    workflow_id = Column(String, ForeignKey("project_analyses.workflow_id"), index=True)
    evidence_id = Column(String)
    openalex_id = Column(String)
    title = Column(Text)
    authors_json = Column(Text, default="[]")
    year = Column(Integer)
    doi = Column(String)
    source_url = Column(Text)
    abstract = Column(Text)
    summary = Column(Text)
    citation_count = Column(Integer, default=0)
    topics_json = Column(Text, default="[]")
    open_access = Column(String, default="")
    source = Column(String, default="")  # openalex-live | openalex-cache | crossref-live | crossref-cache


class ExampleProject(Base):
    __tablename__ = "project_dataset"
    id = Column(String, primary_key=True)
    title = Column(Text)
    description = Column(Text)
    domain = Column(String)
    provenance = Column(String, default="Illustrative example dataset record (manually authored, not a published project)")


class EmbeddingCache(Base):
    __tablename__ = "embedding_metadata"
    cache_key = Column(String, primary_key=True)  # sha256(model + text)
    model = Column(String, index=True)
    dimension = Column(Integer)
    vector_json = Column(Text)
    created_at = Column(DateTime, default=_now)


class SimilarityResult(Base):
    __tablename__ = "similarity_results"
    id = Column(Integer, primary_key=True, autoincrement=True)
    workflow_id = Column(String, index=True)
    title = Column(Text)
    record_type = Column(String)
    score = Column(Float)
    detail_json = Column(Text, default="{}")


class Gap(Base):
    __tablename__ = "research_gaps"
    id = Column(Integer, primary_key=True, autoincrement=True)
    workflow_id = Column(String, index=True)
    title = Column(Text)
    category = Column(String)
    detail_json = Column(Text, default="{}")


class Recommendation(Base):
    __tablename__ = "technology_recommendations"
    id = Column(Integer, primary_key=True, autoincrement=True)
    workflow_id = Column(String, index=True)
    category = Column(String)
    name = Column(String)
    detail_json = Column(Text, default="{}")


class WorkflowLog(Base):
    __tablename__ = "workflow_execution_logs"
    id = Column(Integer, primary_key=True, autoincrement=True)
    workflow_id = Column(String, index=True)
    agent = Column(String)
    status = Column(String)
    duration_seconds = Column(Float, default=0)
    error = Column(Text, default="")
    created_at = Column(DateTime, default=_now)


class ApiCache(Base):
    __tablename__ = "cached_api_responses"
    cache_key = Column(String, primary_key=True)
    payload_json = Column(Text)
    created_at = Column(DateTime, default=_now)


class UsageCounter(Base):
    __tablename__ = "usage_counters"
    key = Column(String, primary_key=True)  # e.g. llm:2026-12-18
    count = Column(Integer, default=0)
