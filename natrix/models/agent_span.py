"""AgentSpan model -- tracks agent hierarchy (parent-child relationships)."""

from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from sqlmodel import SQLModel, Field


def _uuid() -> str:
    return str(uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class AgentSpan(SQLModel, table=True):
    """A span representing an agent's execution within a session.

    Main agents get a root span; sub-agents (Task tool) get child spans
    linked via parent_span_id.
    """

    __tablename__ = "agentspan"

    id: str = Field(default_factory=_uuid, primary_key=True)
    session_id: str = Field(index=True)
    parent_span_id: Optional[str] = Field(default=None, index=True)
    agent_type: str = Field(default="main")
    project_name: str = Field(default="unknown", index=True)
    status: str = Field(default="active")  # active|completed|error
    started_at: datetime = Field(default_factory=_utcnow)
    ended_at: Optional[datetime] = Field(default=None)
    total_events: int = Field(default=0)
    summary: Optional[str] = Field(default=None)
    created_at: datetime = Field(default_factory=_utcnow)
