"""KnowledgeEntry model -- knowledge base entries."""

from datetime import datetime, timezone
from uuid import uuid4

from sqlmodel import SQLModel, Field


def _uuid() -> str:
    return str(uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class KnowledgeEntry(SQLModel, table=True):
    """A knowledge base entry with markdown content and categorization."""

    __tablename__ = "knowledgeentry"

    id: str = Field(default_factory=_uuid, primary_key=True)
    title: str = Field(index=True)
    content: str = ""  # markdown
    tags: str = ""  # comma-separated
    category: str = ""  # note|reference|learning|snippet
    source_url: str = ""
    created_at: datetime = Field(default_factory=_utcnow)
    updated_at: datetime = Field(default_factory=_utcnow)
