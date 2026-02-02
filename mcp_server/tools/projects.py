"""MCP tools for Projects module."""

import mcp_server.db  # noqa: F401

from mcp_server.server import mcp
from natrix.models import Project
from natrix.services import crud
from natrix.services.search import sync_fts, delete_fts


@mcp.tool()
def natrix_list_projects(
    status: str = "",
    offset: int = 0,
    limit: int = 50,
) -> str:
    """List all projects, optionally filtered by status.

    Args:
        status: Filter by status (active|paused|completed|archived). Empty = all.
        offset: Pagination offset.
        limit: Max results (default 50).
    """
    filters = {}
    if status:
        filters["status"] = status

    projects = crud.list_all(Project, filters=filters, offset=offset, limit=limit)
    if not projects:
        return "No projects found."

    lines = [f"Found {len(projects)} project(s):\n"]
    for p in projects:
        tech = f" [{p.tech_stack}]" if p.tech_stack else ""
        lines.append(f"- **{p.name}** (id: {p.id}) — {p.status}{tech}")
        if p.description:
            lines.append(f"  {p.description[:100]}")
    return "\n".join(lines)


@mcp.tool()
def natrix_get_project(project_id: str) -> str:
    """Get a project by ID with full details.

    Args:
        project_id: The project's unique ID.
    """
    project = crud.get_by_id(Project, project_id)
    if not project:
        return f"Project not found: {project_id}"

    return (
        f"# {project.name}\n\n"
        f"**ID:** {project.id}\n"
        f"**Status:** {project.status}\n"
        f"**Tech Stack:** {project.tech_stack}\n"
        f"**Directory:** {project.directory_path}\n"
        f"**Created:** {project.created_at}\n"
        f"**Updated:** {project.updated_at}\n\n"
        f"## Description\n{project.description}\n\n"
        f"## Notes\n{project.notes}"
    )


@mcp.tool()
def natrix_create_project(
    name: str,
    description: str = "",
    tech_stack: str = "",
    status: str = "active",
    directory_path: str = "",
    notes: str = "",
) -> str:
    """Create a new project.

    Args:
        name: Project name (required).
        description: Short description.
        tech_stack: Comma-separated technologies.
        status: Project status (active|paused|completed|archived).
        directory_path: Path to project directory.
        notes: Markdown notes.
    """
    data = {
        "name": name,
        "description": description,
        "tech_stack": tech_stack,
        "status": status,
        "directory_path": directory_path,
        "notes": notes,
    }
    project = crud.create(Project, data)
    sync_fts("project", project.id, data)
    return f"Created project: {project.name} (id: {project.id})"


@mcp.tool()
def natrix_update_project(
    project_id: str,
    name: str = "",
    description: str = "",
    tech_stack: str = "",
    status: str = "",
    directory_path: str = "",
    notes: str = "",
) -> str:
    """Update an existing project. Only provided fields are updated.

    Args:
        project_id: The project's unique ID (required).
        name: New name.
        description: New description.
        tech_stack: New tech stack.
        status: New status.
        directory_path: New directory path.
        notes: New notes.
    """
    data = {}
    if name:
        data["name"] = name
    if description:
        data["description"] = description
    if tech_stack:
        data["tech_stack"] = tech_stack
    if status:
        data["status"] = status
    if directory_path:
        data["directory_path"] = directory_path
    if notes:
        data["notes"] = notes

    if not data:
        return "No fields to update."

    project = crud.update(Project, project_id, data)
    if not project:
        return f"Project not found: {project_id}"

    sync_fts("project", project.id, {
        "name": project.name,
        "description": project.description,
        "notes": project.notes,
        "tech_stack": project.tech_stack,
    })
    return f"Updated project: {project.name} (id: {project.id})"


@mcp.tool()
def natrix_delete_project(project_id: str) -> str:
    """Delete a project by ID.

    Args:
        project_id: The project's unique ID.
    """
    project = crud.get_by_id(Project, project_id)
    if not project:
        return f"Project not found: {project_id}"

    name = project.name
    delete_fts("project", name)
    crud.delete(Project, project_id)
    return f"Deleted project: {name}"
