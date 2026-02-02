"""Generic CRUD operations for all NatriX models."""

from datetime import datetime, timezone
from typing import Type, TypeVar, Optional

from sqlmodel import SQLModel, Session, select

from natrix.models.database import get_session

T = TypeVar("T", bound=SQLModel)


def create(model_class: Type[T], data: dict) -> T:
    """Create a new record."""
    obj = model_class(**data)
    with get_session() as session:
        session.add(obj)
        session.commit()
        session.refresh(obj)
        # Detach from session so it can be used after session closes
        session.expunge(obj)
    return obj


def get_by_id(model_class: Type[T], record_id: str) -> Optional[T]:
    """Get a single record by ID."""
    with get_session() as session:
        obj = session.get(model_class, record_id)
        if obj:
            session.expunge(obj)
        return obj


def list_all(
    model_class: Type[T],
    *,
    filters: Optional[dict] = None,
    offset: int = 0,
    limit: int = 50,
    order_by: Optional[str] = None,
    descending: bool = True,
) -> list[T]:
    """List records with optional filtering, pagination, and ordering.

    Args:
        model_class: The SQLModel class to query.
        filters: Dict of field_name -> value for exact matching.
        offset: Number of records to skip.
        limit: Maximum records to return.
        order_by: Field name to sort by (default: created_at if exists).
        descending: Sort descending if True.
    """
    stmt = select(model_class)

    # Apply filters
    if filters:
        for field_name, value in filters.items():
            if hasattr(model_class, field_name) and value is not None:
                stmt = stmt.where(getattr(model_class, field_name) == value)

    # Apply ordering
    if order_by and hasattr(model_class, order_by):
        col = getattr(model_class, order_by)
        stmt = stmt.order_by(col.desc() if descending else col.asc())
    elif hasattr(model_class, "created_at"):
        stmt = stmt.order_by(model_class.created_at.desc())

    stmt = stmt.offset(offset).limit(limit)

    with get_session() as session:
        results = list(session.exec(stmt).all())
        for obj in results:
            session.expunge(obj)
        return results


def count(model_class: Type[T], *, filters: Optional[dict] = None) -> int:
    """Count records, optionally filtered."""
    from sqlmodel import func

    stmt = select(func.count()).select_from(model_class)
    if filters:
        for field_name, value in filters.items():
            if hasattr(model_class, field_name) and value is not None:
                stmt = stmt.where(getattr(model_class, field_name) == value)

    with get_session() as session:
        return session.exec(stmt).one()


def update(model_class: Type[T], record_id: str, data: dict) -> Optional[T]:
    """Update a record by ID. Returns updated record or None if not found."""
    with get_session() as session:
        obj = session.get(model_class, record_id)
        if not obj:
            return None
        for key, value in data.items():
            if hasattr(obj, key) and key != "id":
                setattr(obj, key, value)
        # Update updated_at if the model has it
        if hasattr(obj, "updated_at"):
            obj.updated_at = datetime.now(timezone.utc)
        session.add(obj)
        session.commit()
        session.refresh(obj)
        session.expunge(obj)
        return obj


def delete(model_class: Type[T], record_id: str) -> bool:
    """Delete a record by ID. Returns True if deleted, False if not found."""
    with get_session() as session:
        obj = session.get(model_class, record_id)
        if not obj:
            return False
        session.delete(obj)
        session.commit()
        return True
