"""API endpoints for agent event capture and retrieval."""

import json
from typing import Optional

from fastapi import APIRouter, Request
from fastapi.responses import JSONResponse

from natrix.services import events as event_svc
from natrix.services import projects as projects_svc
from natrix.api.websocket import broadcast_event, broadcast_span, broadcast_project

router = APIRouter()


@router.post("/events")
async def receive_event(request: Request) -> JSONResponse:
    """Receive an agent event from the Claude Code hook.

    Expects JSON body with:
    - session_id: str (required)
    - tool_name: str
    - tool_input: dict or str
    - tool_output: str
    - event_type: str (default: "tool_call")
    - status: str (default: "success")
    - duration_ms: int (optional)
    """
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)

    session_id = body.get("session_id", "")
    if not session_id:
        return JSONResponse({"error": "session_id is required"}, status_code=400)

    # Normalize tool_input to JSON string
    tool_input = body.get("tool_input", "")
    if isinstance(tool_input, dict):
        tool_input = json.dumps(tool_input, ensure_ascii=False)
    elif not isinstance(tool_input, str):
        tool_input = str(tool_input)

    # Normalize tool_output to string
    tool_output = body.get("tool_output", "")
    if isinstance(tool_output, dict):
        tool_output = json.dumps(tool_output, ensure_ascii=False)
    elif not isinstance(tool_output, str):
        tool_output = str(tool_output)

    # Extract extra_data and project_name for span tracking
    extra_data_raw = body.get("extra_data", {})
    extra_data_str = json.dumps(extra_data_raw, ensure_ascii=False) if isinstance(extra_data_raw, dict) else (extra_data_raw or "")
    extra_data_dict = extra_data_raw if isinstance(extra_data_raw, dict) else {}

    # Detect project name from extra_data
    from natrix.services.project_detector import detect_project
    project_name = detect_project(extra_data_dict)

    event = event_svc.create_event(
        session_id=session_id,
        event_type=body.get("event_type", "tool_call"),
        tool_name=body.get("tool_name", ""),
        tool_input=tool_input,
        tool_output=tool_output,
        status=body.get("status", "success"),
        duration_ms=body.get("duration_ms"),
        extra_data=extra_data_str,
        project_name=project_name,
    )

    # Infer span from event and attach span_id
    from natrix.services.spans import infer_span_from_event
    span_id = infer_span_from_event(
        event_data={
            "tool_name": body.get("tool_name", ""),
            "tool_input": tool_input,
            "status": body.get("status", "success"),
            "extra_data": extra_data_dict,
        },
        session_id=session_id,
        project_name=project_name,
    )
    if span_id:
        event_svc.update_event_span(event.id, span_id)

    # Broadcast event via WebSocket
    event_dict = {
        "event_id": event.id,
        "session_id": session_id,
        "span_id": span_id,
        "project_name": project_name,
        "tool_name": body.get("tool_name", ""),
        "tool_input": tool_input[:2048],
        "tool_output": tool_output[:2048],
        "status": body.get("status", "success"),
        "event_type": body.get("event_type", "tool_call"),
        "timestamp": event.timestamp.isoformat() if event.timestamp else "",
        "duration_ms": body.get("duration_ms"),
    }
    try:
        await broadcast_event(event_dict)
    except Exception:
        pass  # Never let broadcast failure block the API response

    return JSONResponse({"ok": True, "event_id": event.id})


@router.post("/events/session-end")
async def end_session(request: Request) -> JSONResponse:
    """Mark a session as completed."""
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)

    session_id = body.get("session_id", "")
    if not session_id:
        return JSONResponse({"error": "session_id is required"}, status_code=400)

    success = event_svc.end_session(
        session_id=session_id,
        summary=body.get("summary", ""),
    )
    return JSONResponse({"ok": success})


@router.get("/events/recent")
async def get_recent_events(limit: int = 50) -> JSONResponse:
    """Get the most recent events (for polling)."""
    events = event_svc.get_recent_events(limit=min(limit, 200))
    return JSONResponse({"events": events})


@router.get("/events/sessions")
async def get_sessions(limit: int = 20, offset: int = 0) -> JSONResponse:
    """Get recent agent sessions."""
    sessions = event_svc.list_sessions(limit=min(limit, 100), offset=offset)
    return JSONResponse({"sessions": sessions})


@router.get("/events/session/{session_id}")
async def get_session(session_id: str) -> JSONResponse:
    """Get a specific session with its events."""
    session = event_svc.get_session_by_id(session_id)
    if not session:
        return JSONResponse({"error": "Session not found"}, status_code=404)

    events = event_svc.list_events(session_id, limit=200)
    return JSONResponse({"session": session, "events": events})


@router.get("/events/active")
async def get_active_session() -> JSONResponse:
    """Get the currently active session."""
    session = event_svc.get_active_session()
    return JSONResponse({"session": session})


# -- Span endpoints --

@router.get("/spans/active")
async def get_active_spans() -> JSONResponse:
    """Get all currently active spans across all sessions."""
    from natrix.services.spans import get_active_spans as _get_active_spans
    spans = _get_active_spans()
    return JSONResponse({"spans": spans})


@router.get("/spans/{session_id}")
async def get_session_spans(session_id: str) -> JSONResponse:
    """Get all spans (hierarchy) for a session."""
    from natrix.services.spans import get_session_spans as _get_session_spans
    spans = _get_session_spans(session_id)
    return JSONResponse({"spans": spans})


# -- Project endpoints --

@router.post("/projects/register")
async def register_project(request: Request) -> JSONResponse:
    """Register a project (called by VS Code on folder open).

    Expects JSON body with:
    - project_name: str (required)
    - project_dir: str (required)
    """
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)

    project_name = body.get("project_name", "")
    project_dir = body.get("project_dir", "")
    if not project_name or not project_dir:
        return JSONResponse(
            {"error": "project_name and project_dir are required"},
            status_code=400,
        )

    project = projects_svc.register_project(project_name, project_dir)

    # Start timeout checker if not already running
    await projects_svc.start_timeout_checker(broadcast_project)

    try:
        await broadcast_project("project:register", project)
    except Exception:
        pass

    return JSONResponse({"ok": True, "project": project})


@router.post("/projects/heartbeat")
async def project_heartbeat(request: Request) -> JSONResponse:
    """Heartbeat from a running VS Code project."""
    try:
        body = await request.json()
    except Exception:
        return JSONResponse({"error": "Invalid JSON"}, status_code=400)

    project_name = body.get("project_name", "")
    if not project_name:
        return JSONResponse({"error": "project_name is required"}, status_code=400)

    ok = projects_svc.heartbeat(project_name)
    return JSONResponse({"ok": ok})


@router.get("/projects")
async def list_projects() -> JSONResponse:
    """List all registered projects."""
    return JSONResponse({"projects": projects_svc.get_all_projects()})


@router.get("/projects/active")
async def list_active_projects() -> JSONResponse:
    """List only active projects."""
    return JSONResponse({"projects": projects_svc.get_active_projects()})
