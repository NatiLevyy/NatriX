"""MCP tools for MCP Servers module (read + update only, no create/delete)."""

import mcp_server.db  # noqa: F401

from mcp_server.server import mcp
from natrix.models import MCPServer
from natrix.services import crud


@mcp.tool()
def natrix_list_mcps(
    status: str = "",
    offset: int = 0,
    limit: int = 50,
) -> str:
    """List all registered MCP servers.

    Args:
        status: Filter by status (connected|disconnected|error). Empty = all.
        offset: Pagination offset.
        limit: Max results (default 50).
    """
    filters = {}
    if status:
        filters["status"] = status

    servers = crud.list_all(MCPServer, filters=filters, offset=offset, limit=limit)
    if not servers:
        return "No MCP servers registered."

    lines = [f"Found {len(servers)} MCP server(s):\n"]
    for s in servers:
        status_icon = {"connected": "[OK]", "disconnected": "[--]", "error": "[!!]"}.get(s.status, "[??]")
        lines.append(f"- {status_icon} **{s.name}** (id: {s.id}) — {s.status}")
        if s.description:
            lines.append(f"  {s.description[:100]}")
        if s.command:
            lines.append(f"  Command: {s.command} {s.args}")
    return "\n".join(lines)


@mcp.tool()
def natrix_get_mcp(mcp_id: str) -> str:
    """Get an MCP server by ID with full config.

    Args:
        mcp_id: The MCP server's unique ID.
    """
    server = crud.get_by_id(MCPServer, mcp_id)
    if not server:
        return f"MCP server not found: {mcp_id}"

    return (
        f"# {server.name}\n\n"
        f"**ID:** {server.id}\n"
        f"**Status:** {server.status}\n"
        f"**Command:** {server.command}\n"
        f"**Args:** {server.args}\n"
        f"**Env Vars:** {server.env_vars}\n"
        f"**Config Source:** {server.config_source}\n"
        f"**Created:** {server.created_at}\n"
        f"**Updated:** {server.updated_at}\n\n"
        f"## Description\n{server.description}\n\n"
        f"## Discovered Tools\n{server.tools_json or 'No tools discovered'}"
    )


@mcp.tool()
def natrix_update_mcp(
    mcp_id: str,
    name: str = "",
    description: str = "",
    command: str = "",
    args: str = "",
    env_vars: str = "",
    status: str = "",
    tools_json: str = "",
    config_source: str = "",
) -> str:
    """Update an MCP server's configuration.

    Args:
        mcp_id: The MCP server's unique ID (required).
        name: New name.
        description: New description.
        command: New command (e.g. "python", "npx").
        args: New args JSON array.
        env_vars: New env vars JSON object.
        status: New status (connected|disconnected|error).
        tools_json: New discovered tools JSON array.
        config_source: New config source path.
    """
    data = {}
    if name:
        data["name"] = name
    if description:
        data["description"] = description
    if command:
        data["command"] = command
    if args:
        data["args"] = args
    if env_vars:
        data["env_vars"] = env_vars
    if status:
        data["status"] = status
    if tools_json:
        data["tools_json"] = tools_json
    if config_source:
        data["config_source"] = config_source

    if not data:
        return "No fields to update."

    server = crud.update(MCPServer, mcp_id, data)
    if not server:
        return f"MCP server not found: {mcp_id}"

    return f"Updated MCP server: {server.name} (id: {server.id})"
