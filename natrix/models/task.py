"""Task models -- Kanban board, columns, and cards."""

from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from sqlmodel import SQLModel, Field


def _uuid() -> str:
    return str(uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Board(SQLModel, table=True):
    """A Kanban board containing columns and cards."""

    id: str = Field(default_factory=_uuid, primary_key=True)
    name: str
    created_at: datetime = Field(default_factory=_utcnow)


class Column(SQLModel, table=True):
    """A column within a Kanban board."""

    __tablename__ = "column"

    id: str = Field(default_factory=_uuid, primary_key=True)
    board_id: str = Field(foreign_key="board.id", index=True)
    name: str
    position: int = 0


class Card(SQLModel, table=True):
    """A task card within a Kanban column."""

    id: str = Field(default_factory=_uuid, primary_key=True)
    column_id: str = Field(foreign_key="column.id", index=True)
    title: str
    description: str = ""
    priority: str = "medium"  # low|medium|high|urgent
    assignee: str = ""  # "human" or "agent"
    labels: str = ""  # comma-separated
    position: int = 0
    due_date: Optional[datetime] = None
    created_at: datetime = Field(default_factory=_utcnow)
    updated_at: datetime = Field(default_factory=_utcnow)
