"""Event service -- agent session and event management."""

import json
from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from sqlmodel import select, func

from natrix.models.agent_event import AgentSession, AgentEvent
from natrix.models.database import get_session


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def get_or_create_session(session_id: str) -> AgentSession:
    """Get an existing session or create a new one."""
    with get_session() as db:
        session = db.get(AgentSession, session_id)
        if session:
            db.expunge(session)
            return session
        # Create new session
        session = AgentSession(
            id=session_id,
            started_at=_utcnow(),
            status="active",
            total_events=0,
        )
        db.add(session)
        db.commit()
        db.refresh(session)
        db.expunge(session)
        return session


def create_event(
    session_id: str,
    event_type: str,
    tool_name: str = "",
    tool_input: str = "",
    tool_output: str = "",
    status: str = "success",
    duration_ms: Optional[int] = None,
    extra_data: str = "",
    project_name: str = "unknown",
) -> AgentEvent:
    """Create a new agent event and update session counters."""
    # Ensure session exists
    get_or_create_session(session_id)

    # Truncate tool_output to 10KB
    if len(tool_output) > 10240:
        tool_output = tool_output[:10240] + "\n... [truncated]"

    event = AgentEvent(
        id=str(uuid4()),
        session_id=session_id,
        event_type=event_type,
        tool_name=tool_name,
        tool_input=tool_input,
        tool_output=tool_output,
        status=status,
        timestamp=_utcnow(),
        duration_ms=duration_ms,
        extra_data=extra_data,
        project_name=project_name,
    )

    with get_session() as db:
        db.add(event)
        # Increment session event count
        sess = db.get(AgentSession, session_id)
        if sess:
            sess.total_events = (sess.total_events or 0) + 1
        db.commit()
        db.refresh(event)
        db.expunge(event)
    return event


def update_event_span(event_id: str, span_id: str) -> bool:
    """Attach a span_id to an existing event."""
    with get_session() as db:
        event = db.get(AgentEvent, event_id)
        if not event:
            return False
        event.span_id = span_id
        db.add(event)
        db.commit()
        return True


def list_sessions(limit: int = 20, offset: int = 0) -> list[dict]:
    """List recent agent sessions."""
    stmt = (
        select(AgentSession)
        .order_by(AgentSession.started_at.desc())
        .offset(offset)
        .limit(limit)
    )
    with get_session() as db:
        sessions = list(db.exec(stmt).all())
        return [
            {
                "id": s.id,
                "started_at": s.started_at.isoformat() if s.started_at else "",
                "ended_at": s.ended_at.isoformat() if s.ended_at else "",
                "status": s.status,
                "total_events": s.total_events,
                "summary": s.summary,
            }
            for s in sessions
        ]


def list_events(
    session_id: str, limit: int = 100, offset: int = 0
) -> list[dict]:
    """List events for a specific session."""
    stmt = (
        select(AgentEvent)
        .where(AgentEvent.session_id == session_id)
        .order_by(AgentEvent.timestamp.desc())
        .offset(offset)
        .limit(limit)
    )
    with get_session() as db:
        events = list(db.exec(stmt).all())
        return [_event_to_dict(e) for e in events]


def get_recent_events(limit: int = 50) -> list[dict]:
    """Get the most recent events across all sessions."""
    stmt = (
        select(AgentEvent)
        .order_by(AgentEvent.timestamp.desc())
        .limit(limit)
    )
    with get_session() as db:
        events = list(db.exec(stmt).all())
        return [_event_to_dict(e) for e in events]


def get_session_by_id(session_id: str) -> Optional[dict]:
    """Get a single session by ID."""
    with get_session() as db:
        session = db.get(AgentSession, session_id)
        if not session:
            return None
        return {
            "id": session.id,
            "started_at": session.started_at.isoformat() if session.started_at else "",
            "ended_at": session.ended_at.isoformat() if session.ended_at else "",
            "status": session.status,
            "total_events": session.total_events,
            "summary": session.summary,
        }


def end_session(session_id: str, summary: str = "") -> bool:
    """Mark a session as completed."""
    with get_session() as db:
        session = db.get(AgentSession, session_id)
        if not session:
            return False
        session.status = "completed"
        session.ended_at = _utcnow()
        if summary:
            session.summary = summary
        db.add(session)
        db.commit()
        return True


def get_active_session() -> Optional[dict]:
    """Get the currently active session (if any)."""
    stmt = (
        select(AgentSession)
        .where(AgentSession.status == "active")
        .order_by(AgentSession.started_at.desc())
        .limit(1)
    )
    with get_session() as db:
        session = db.exec(stmt).first()
        if not session:
            return None
        return {
            "id": session.id,
            "started_at": session.started_at.isoformat() if session.started_at else "",
            "ended_at": session.ended_at.isoformat() if session.ended_at else "",
            "status": session.status,
            "total_events": session.total_events,
            "summary": session.summary,
        }


def count_events_since(session_id: str, after_id: str = "") -> int:
    """Count events in a session that came after a given event ID (for polling)."""
    stmt = select(func.count()).select_from(AgentEvent).where(
        AgentEvent.session_id == session_id
    )
    if after_id:
        # Get the timestamp of the reference event
        with get_session() as db:
            ref = db.get(AgentEvent, after_id)
            if ref:
                stmt = stmt.where(AgentEvent.timestamp > ref.timestamp)
    with get_session() as db:
        return db.exec(stmt).one()


def _event_to_dict(e: AgentEvent) -> dict:
    """Convert an AgentEvent to a serializable dict."""
    return {
        "id": e.id,
        "session_id": e.session_id,
        "event_type": e.event_type,
        "tool_name": e.tool_name,
        "tool_input": e.tool_input,
        "tool_output": e.tool_output,
        "status": e.status,
        "timestamp": e.timestamp.isoformat() if e.timestamp else "",
        "duration_ms": e.duration_ms,
        "extra_data": e.extra_data,
        "span_id": e.span_id,
        "project_name": e.project_name,
    }
