"""Pydantic request/response schemas."""
from typing import List, Optional
from pydantic import BaseModel, Field, field_validator


class AnalyzeRequest(BaseModel):
    title: str = Field(..., min_length=3, max_length=300)
    description: str = Field(..., min_length=20, max_length=5000)
    domain: str = ""
    preferred_technologies: str = ""
    constraints: str = ""

    @field_validator("title", "description")
    @classmethod
    def not_blank(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("must not be blank")
        return v.strip()


class AnalyzeResponse(BaseModel):
    workflow_id: str
    status: str


class AgentStatus(BaseModel):
    name: str
    status: str  # pending|running|completed|partial|failed
    duration_seconds: Optional[float] = None
    error: Optional[str] = None
