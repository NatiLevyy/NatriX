"""Skill model -- reusable Claude Code skills and techniques."""

from datetime import datetime, timezone
from uuid import uuid4

from sqlmodel import SQLModel, Field


def _uuid() -> str:
    return str(uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Skill(SQLModel, table=True):
    """A Claude Code skill with triggers, content, and metadata."""

    id: str = Field(default_factory=_uuid, primary_key=True)
    name: str = Field(index=True)
    description: str = ""
    triggers: str = ""  # comma-separated slash commands
    file_path: str = ""  # path to SKILL.md
    category: str = ""  # e.g. "development", "research"
    tags: str = ""  # comma-separated
    content: str = ""  # full skill content (markdown)
    created_at: datetime = Field(default_factory=_utcnow)
    updated_at: datetime = Field(default_factory=_utcnow)
