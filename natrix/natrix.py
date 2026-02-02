"""NatriX -- AI Development Command Center."""

import reflex as rx

from natrix.styles import GLOBAL_STYLES
from natrix.components.layout.shell import layout_shell
from natrix.models.database import init_db

# Pages
from natrix.pages.dashboard import dashboard_page
from natrix.pages.skills import skills_page
from natrix.pages.projects import projects_page
from natrix.pages.prompts import prompts_page
from natrix.pages.mcp_servers import mcp_servers_page
from natrix.pages.tasks import tasks_page
from natrix.pages.knowledge import knowledge_page
from natrix.pages.observability import observability_page

# API
from fastapi import FastAPI
from natrix.api.events import router as events_router
from natrix.api.websocket import socket_app

# Initialize database on import (creates tables if they don't exist)
init_db()


# -- Route handlers --

def index() -> rx.Component:
    return layout_shell(dashboard_page())


def skills() -> rx.Component:
    return layout_shell(skills_page())


def projects() -> rx.Component:
    return layout_shell(projects_page())


def prompts() -> rx.Component:
    return layout_shell(prompts_page())


def mcp() -> rx.Component:
    return layout_shell(mcp_servers_page())


def tasks() -> rx.Component:
    return layout_shell(tasks_page())


def knowledge() -> rx.Component:
    return layout_shell(knowledge_page())


def observability() -> rx.Component:
    return layout_shell(observability_page())


# -- App --

app = rx.App(
    head_components=[
        rx.el.style(GLOBAL_STYLES),
        rx.el.link(rel="icon", href="/favicon.svg", type="image/svg+xml"),
    ],
)
app.add_page(index, route="/", title="NatriX")
app.add_page(skills, route="/skills", title="NatriX - Skills")
app.add_page(projects, route="/projects", title="NatriX - Projects")
app.add_page(prompts, route="/prompts", title="NatriX - Prompts")
app.add_page(mcp, route="/mcp", title="NatriX - MCP Servers")
app.add_page(tasks, route="/tasks", title="NatriX - Tasks")
app.add_page(knowledge, route="/knowledge", title="NatriX - Knowledge")
app.add_page(observability, route="/observability", title="NatriX - Observability")

# Register API routes for agent event capture
_events_api = FastAPI()
_events_api.include_router(events_router)
app._api.mount("/api", _events_api)

# Mount Socket.IO: bypass socketio.ASGIApp (broken with Starlette sub-mounts)
# and forward directly to the engineio handler via a thin ASGI adapter.
from natrix.api.websocket import sio as _sio
from starlette.routing import Mount as _Mount


class _SocketIOAdapter:
    """Thin ASGI adapter that forwards all requests to the engineio server."""

    def __init__(self, sio_server):
        self._sio = sio_server

    async def __call__(self, scope, receive, send):
        await self._sio.eio.handle_request(scope, receive, send)


app._api.router.routes.insert(0, _Mount("/socket.io", app=_SocketIOAdapter(_sio)))
