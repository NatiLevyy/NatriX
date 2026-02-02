"""Span tracker service -- infer agent hierarchy from event patterns."""

import json
from datetime import datetime, timezone
from typing import Optional
from uuid import uuid4

from sqlmodel import select

from natrix.models.agent_span import AgentSpan
from natrix.models.database import get_session


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _span_to_dict(span: AgentSpan) -> dict:
    """Convert an AgentSpan to a serializable dict."""
    return {
        "id": span.id,
        "session_id": span.session_id,
        "parent_span_id": span.parent_span_id,
        "agent_type": span.agent_type,
        "project_name": span.project_name,
        "status": span.status,
        "started_at": span.started_at.isoformat() if span.started_at else "",
        "ended_at": span.ended_at.isoformat() if span.ended_at else None,
        "total_events": span.total_events,
        "summary": span.summary,
    }


def get_or_create_main_span(session_id: str, project_name: str) -> AgentSpan:
    """Get or create the main (root) span for a session."""
    with get_session() as db:
        stmt = (
            select(AgentSpan)
            .where(AgentSpan.session_id == session_id)
            .where(AgentSpan.parent_span_id == None)  # noqa: E711
            .where(AgentSpan.agent_type == "main")
        )
        existing = db.exec(stmt).first()
        if existing:
            db.expunge(existing)
            return existing

        span = AgentSpan(
            id=str(uuid4()),
            session_id=session_id,
            parent_span_id=None,
            agent_type="main",
            project_name=project_name,
            status="active",
            started_at=_utcnow(),
            total_events=0,
        )
        db.add(span)
        db.commit()
        db.refresh(span)
        db.expunge(span)

        # Broadcast span start
        try:
            import asyncio
            from natrix.api.websocket import broadcast_span
            loop = asyncio.get_event_loop()
            if loop.is_running():
                asyncio.ensure_future(broadcast_span("agent:span_start", {
                    "span_id": span.id,
                    "session_id": session_id,
                    "parent_span_id": None,
                    "agent_type": "main",
                    "project_name": project_name,
                    "started_at": span.started_at.isoformat(),
                }))
        except Exception:
            pass

        return span


def create_child_span(
    session_id: str,
    parent_span_id: str,
    agent_type: str,
    project_name: str,
) -> AgentSpan:
    """Create a child span when Task tool is detected."""
    span = AgentSpan(
        id=str(uuid4()),
        session_id=session_id,
        parent_span_id=parent_span_id,
        agent_type=agent_type,
        project_name=project_name,
        status="active",
        started_at=_utcnow(),
        total_events=0,
    )
    with get_session() as db:
        db.add(span)
        db.commit()
        db.refresh(span)
        db.expunge(span)

    # Broadcast span start
    try:
        import asyncio
        from natrix.api.websocket import broadcast_span
        loop = asyncio.get_event_loop()
        if loop.is_running():
            asyncio.ensure_future(broadcast_span("agent:span_start", {
                "span_id": span.id,
                "session_id": session_id,
                "parent_span_id": parent_span_id,
                "agent_type": agent_type,
                "project_name": project_name,
                "started_at": span.started_at.isoformat(),
            }))
    except Exception:
        pass

    return span


def close_span(
    span_id: str,
    status: str = "completed",
    summary: Optional[str] = None,
) -> Optional[AgentSpan]:
    """Close a span (agent finished)."""
    with get_session() as db:
        span = db.get(AgentSpan, span_id)
        if not span:
            return None
        span.status = status
        span.ended_at = _utcnow()
        if summary:
            span.summary = summary
        db.add(span)
        db.commit()
        db.refresh(span)
        db.expunge(span)

    # Broadcast span end
    try:
        import asyncio
        from natrix.api.websocket import broadcast_span
        loop = asyncio.get_event_loop()
        if loop.is_running():
            asyncio.ensure_future(broadcast_span("agent:span_end", {
                "span_id": span.id,
                "status": status,
                "ended_at": span.ended_at.isoformat() if span.ended_at else "",
                "summary": summary,
            }))
    except Exception:
        pass

    return span


def _increment_span_events(span_id: str) -> None:
    """Increment the event count on a span."""
    with get_session() as db:
        span = db.get(AgentSpan, span_id)
        if span:
            span.total_events = (span.total_events or 0) + 1
            db.add(span)
            db.commit()


def infer_span_from_event(
    event_data: dict,
    session_id: str,
    project_name: str = "unknown",
) -> Optional[str]:
    """Main logic: detect Task tool calls to create child spans,
    detect completion patterns to close them.

    Logic:
    1. If tool_name == "Task" and extra_data has agent_context:
       - Parse for subagent_type -> create child span
       - Return new span_id
    2. If event indicates sub-agent completion:
       - Close the most recent open child span
    3. Otherwise:
       - Return the current active span_id for this session
    """
    tool_name = event_data.get("tool_name", "")
    status = event_data.get("status", "success")
    extra_data = event_data.get("extra_data", {})

    # Ensure main span exists
    main_span = get_or_create_main_span(session_id, project_name)

    # 1. Task tool detected -> create child span
    if tool_name == "Task":
        agent_context = extra_data.get("agent_context", {}) if isinstance(extra_data, dict) else {}
        subagent_type = agent_context.get("subagent_type", "")

        if not subagent_type:
            # Try parsing tool_input for subagent_type
            tool_input = event_data.get("tool_input", "")
            try:
                input_data = json.loads(tool_input) if isinstance(tool_input, str) else tool_input
                if isinstance(input_data, dict):
                    subagent_type = input_data.get("subagent_type", "unknown")
            except (json.JSONDecodeError, TypeError):
                subagent_type = "unknown"

        if subagent_type:
            # Find the current active span (deepest) to be the parent
            active_span = _get_deepest_active_span(session_id)
            parent_id = active_span.id if active_span else main_span.id
            child = create_child_span(session_id, parent_id, subagent_type, project_name)
            return child.id

    # 2. Check for sub-agent completion pattern
    # If we see a "TaskOutput" or similar completion indicator, close newest child
    if tool_name in ("TaskOutput", "TaskStop"):
        newest_child = _get_newest_active_child(session_id)
        if newest_child:
            close_span(newest_child.id, status="completed" if status == "success" else "error")

    # 3. Return current active span and increment its event count
    active_span = _get_deepest_active_span(session_id)
    current_span_id = active_span.id if active_span else main_span.id
    _increment_span_events(current_span_id)
    return current_span_id


def _get_deepest_active_span(session_id: str) -> Optional[AgentSpan]:
    """Get the deepest (most recently created) active span for a session."""
    with get_session() as db:
        stmt = (
            select(AgentSpan)
            .where(AgentSpan.session_id == session_id)
            .where(AgentSpan.status == "active")
            .order_by(AgentSpan.started_at.desc())
            .limit(1)
        )
        span = db.exec(stmt).first()
        if span:
            db.expunge(span)
        return span


def _get_newest_active_child(session_id: str) -> Optional[AgentSpan]:
    """Get the most recent active child span (non-main) for a session."""
    with get_session() as db:
        stmt = (
            select(AgentSpan)
            .where(AgentSpan.session_id == session_id)
            .where(AgentSpan.status == "active")
            .where(AgentSpan.parent_span_id != None)  # noqa: E711
            .order_by(AgentSpan.started_at.desc())
            .limit(1)
        )
        span = db.exec(stmt).first()
        if span:
            db.expunge(span)
        return span


def get_active_spans() -> list[dict]:
    """Get all currently active spans across all sessions."""
    with get_session() as db:
        stmt = (
            select(AgentSpan)
            .where(AgentSpan.status == "active")
            .order_by(AgentSpan.started_at.desc())
        )
        spans = list(db.exec(stmt).all())
        return [_span_to_dict(s) for s in spans]


def get_session_spans(session_id: str) -> list[dict]:
    """Get all spans (hierarchy) for a session."""
    with get_session() as db:
        stmt = (
            select(AgentSpan)
            .where(AgentSpan.session_id == session_id)
            .order_by(AgentSpan.started_at.asc())
        )
        spans = list(db.exec(stmt).all())
        return [_span_to_dict(s) for s in spans]


def get_spans_by_project(project_name: str) -> list[dict]:
    """Get active spans filtered by project."""
    with get_session() as db:
        stmt = (
            select(AgentSpan)
            .where(AgentSpan.project_name == project_name)
            .where(AgentSpan.status == "active")
            .order_by(AgentSpan.started_at.desc())
        )
        spans = list(db.exec(stmt).all())
        return [_span_to_dict(s) for s in spans]
