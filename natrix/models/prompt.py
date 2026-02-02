"""Prompt and PromptVersion models -- versioned prompt management."""

from datetime import datetime, timezone
from uuid import uuid4

from sqlmodel import SQLModel, Field


def _uuid() -> str:
    return str(uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Prompt(SQLModel, table=True):
    """A prompt template with versioning and categorization."""

    id: str = Field(default_factory=_uuid, primary_key=True)
    name: str = Field(index=True)
    description: str = ""
    content: str = ""  # the actual prompt text
    category: str = "template"  # system_prompt|meta_prompt|template|snippet
    version: int = 1
    tags: str = ""  # comma-separated
    created_at: datetime = Field(default_factory=_utcnow)
    updated_at: datetime = Field(default_factory=_utcnow)


class PromptVersion(SQLModel, table=True):
    """A historical version of a prompt's content."""

    __tablename__ = "promptversion"

    id: str = Field(default_factory=_uuid, primary_key=True)
    prompt_id: str = Field(foreign_key="prompt.id", index=True)
    version: int
    content: str = ""
    created_at: datetime = Field(default_factory=_utcnow)
