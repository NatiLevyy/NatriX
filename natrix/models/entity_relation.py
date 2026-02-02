"""EntityRelation model -- cross-module links between entities."""

from datetime import datetime, timezone
from uuid import uuid4

from sqlmodel import SQLModel, Field


def _uuid() -> str:
    return str(uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class EntityRelation(SQLModel, table=True):
    """A link between two entities across modules (e.g. project <-> skill)."""

    __tablename__ = "entityrelation"

    id: str = Field(default_factory=_uuid, primary_key=True)
    source_type: str = Field(index=True)  # "project", "skill", "prompt", etc.
    source_id: str
    target_type: str = Field(index=True)
    target_id: str
    created_at: datetime = Field(default_factory=_utcnow)
