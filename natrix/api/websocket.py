"""WebSocket server using python-socketio for real-time event broadcasting."""

import socketio

# Create Socket.IO server
sio = socketio.AsyncServer(
    async_mode="asgi",
    cors_allowed_origins=["http://localhost:3000", "http://localhost:3001", "http://localhost:3002"],
    logger=False,
)

# Create ASGI app for mounting
socket_app = socketio.ASGIApp(sio, socketio_path="/socket.io")


@sio.event
async def connect(sid, environ):
    """Client connected -- auto-join the 'all' room."""
    await sio.enter_room(sid, "all")


@sio.event
async def join_room(sid, data):
    """Client requests to join a specific room."""
    room = data.get("room", "all")
    await sio.enter_room(sid, room)


@sio.event
async def leave_room(sid, data):
    """Client requests to leave a specific room."""
    room = data.get("room", "all")
    await sio.leave_room(sid, room)


async def broadcast_event(event_data: dict):
    """Called by event API after persisting event.

    Broadcasts to:
    - 'all' room (all connected clients)
    - 'project:{name}' room (project-specific listeners)
    - 'session:{id}' room (session-specific listeners)
    """
    session_id = event_data.get("session_id", "")
    project_name = event_data.get("project_name", "unknown")

    await sio.emit("agent:event", event_data, room="all")
    await sio.emit("agent:event", event_data, room=f"project:{project_name}")
    await sio.emit("agent:event", event_data, room=f"session:{session_id}")


async def broadcast_span(event_name: str, span_data: dict):
    """Broadcast span start/end events."""
    await sio.emit(event_name, span_data, room="all")


async def broadcast_project(event_name: str, project_data: dict):
    """Broadcast project register/inactive events."""
    await sio.emit(event_name, project_data, room="all")
