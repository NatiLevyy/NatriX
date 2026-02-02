"""AgentSession and AgentEvent models -- agent observability data."""

from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from sqlmodel import SQLModel, Field


def _uuid() -> str:
    return str(uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class AgentSession(SQLModel, table=True):
    """A Claude Code agent session (one per invocation)."""

    __tablename__ = "agentsession"

    id: str = Field(default_factory=_uuid, primary_key=True)
    started_at: datetime = Field(default_factory=_utcnow)
    ended_at: Optional[datetime] = None
    status: str = "active"  # active|completed|error|idle
    total_events: int = 0
    summary: str = ""
    created_at: datetime = Field(default_factory=_utcnow)


class AgentEvent(SQLModel, table=True):
    """An individual event within an agent session."""

    __tablename__ = "agentevent"

    id: str = Field(default_factory=_uuid, primary_key=True)
    session_id: str = Field(foreign_key="agentsession.id", index=True)
    event_type: str  # tool_call|tool_result|thinking|error|session_start|session_end
    tool_name: str = ""
    tool_input: str = ""  # JSON
    tool_output: str = ""  # JSON (truncated to 10KB)
    status: str = "pending"  # success|error|pending
    timestamp: datetime = Field(default_factory=_utcnow, index=True)
    duration_ms: Optional[int] = None
    extra_data: str = ""  # JSON for extra metadata
    span_id: Optional[str] = Field(default=None, index=True)
    project_name: str = Field(default="unknown")
    created_at: datetime = Field(default_factory=_utcnow)
