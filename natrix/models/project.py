"""Project model -- AI development projects."""

from datetime import datetime, timezone
from uuid import uuid4

from sqlmodel import SQLModel, Field


def _uuid() -> str:
    return str(uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Project(SQLModel, table=True):
    """A development project with status, tech stack, and notes."""

    id: str = Field(default_factory=_uuid, primary_key=True)
    name: str = Field(index=True)
    description: str = ""
    tech_stack: str = ""  # comma-separated
    status: str = "active"  # active|paused|completed|archived
    directory_path: str = ""
    notes: str = ""  # markdown
    created_at: datetime = Field(default_factory=_utcnow)
    updated_at: datetime = Field(default_factory=_utcnow)
