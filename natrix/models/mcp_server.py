"""MCPServer model -- MCP server configurations and status."""

from datetime import datetime, timezone
from uuid import uuid4

from sqlmodel import SQLModel, Field


def _uuid() -> str:
    return str(uuid4())


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class MCPServer(SQLModel, table=True):
    """An MCP server with connection config, status, and discovered tools."""

    __tablename__ = "mcpserver"

    id: str = Field(default_factory=_uuid, primary_key=True)
    name: str = Field(index=True)
    description: str = ""
    command: str = ""  # e.g. "python", "npx"
    args: str = ""  # JSON array of args
    env_vars: str = ""  # JSON object of env vars
    status: str = "disconnected"  # connected|disconnected|error
    tools_json: str = ""  # JSON array of discovered tools
    config_source: str = ""  # path to .mcp.json
    created_at: datetime = Field(default_factory=_utcnow)
    updated_at: datetime = Field(default_factory=_utcnow)
