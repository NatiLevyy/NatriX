"""MCP tools for Skills module."""

import mcp_server.db  # noqa: F401 -- ensures DB is initialized

from mcp_server.server import mcp
from natrix.models import Skill
from natrix.services import crud
from natrix.services.search import sync_fts, delete_fts


@mcp.tool()
def natrix_list_skills(
    category: str = "",
    offset: int = 0,
    limit: int = 50,
) -> str:
    """List all skills, optionally filtered by category.

    Args:
        category: Filter by category (empty = all).
        offset: Pagination offset.
        limit: Max results (default 50).
    """
    filters = {}
    if category:
        filters["category"] = category

    skills = crud.list_all(Skill, filters=filters, offset=offset, limit=limit)
    if not skills:
        return "No skills found."

    lines = [f"Found {len(skills)} skill(s):\n"]
    for s in skills:
        tags = f" [{s.tags}]" if s.tags else ""
        lines.append(f"- **{s.name}** (id: {s.id})")
        lines.append(f"  Category: {s.category or 'none'}{tags}")
        if s.description:
            lines.append(f"  {s.description[:100]}")
    return "\n".join(lines)


@mcp.tool()
def natrix_get_skill(skill_id: str) -> str:
    """Get a skill by ID with full content.

    Args:
        skill_id: The skill's unique ID.
    """
    skill = crud.get_by_id(Skill, skill_id)
    if not skill:
        return f"Skill not found: {skill_id}"

    return (
        f"# {skill.name}\n\n"
        f"**ID:** {skill.id}\n"
        f"**Category:** {skill.category}\n"
        f"**Tags:** {skill.tags}\n"
        f"**Triggers:** {skill.triggers}\n"
        f"**File Path:** {skill.file_path}\n"
        f"**Created:** {skill.created_at}\n"
        f"**Updated:** {skill.updated_at}\n\n"
        f"## Description\n{skill.description}\n\n"
        f"## Content\n{skill.content}"
    )


@mcp.tool()
def natrix_create_skill(
    name: str,
    description: str = "",
    content: str = "",
    category: str = "",
    tags: str = "",
    triggers: str = "",
    file_path: str = "",
) -> str:
    """Create a new skill.

    Args:
        name: Skill name (required).
        description: Short description.
        content: Full skill content (markdown).
        category: Category (e.g. "development", "research").
        tags: Comma-separated tags.
        triggers: Comma-separated slash commands.
        file_path: Path to SKILL.md file.
    """
    data = {
        "name": name,
        "description": description,
        "content": content,
        "category": category,
        "tags": tags,
        "triggers": triggers,
        "file_path": file_path,
    }
    skill = crud.create(Skill, data)
    sync_fts("skill", skill.id, data)
    return f"Created skill: {skill.name} (id: {skill.id})"


@mcp.tool()
def natrix_update_skill(
    skill_id: str,
    name: str = "",
    description: str = "",
    content: str = "",
    category: str = "",
    tags: str = "",
    triggers: str = "",
    file_path: str = "",
) -> str:
    """Update an existing skill. Only provided fields are updated.

    Args:
        skill_id: The skill's unique ID (required).
        name: New name.
        description: New description.
        content: New content.
        category: New category.
        tags: New tags.
        triggers: New triggers.
        file_path: New file path.
    """
    # Build update dict with only non-empty values
    data = {}
    if name:
        data["name"] = name
    if description:
        data["description"] = description
    if content:
        data["content"] = content
    if category:
        data["category"] = category
    if tags:
        data["tags"] = tags
    if triggers:
        data["triggers"] = triggers
    if file_path:
        data["file_path"] = file_path

    if not data:
        return "No fields to update."

    skill = crud.update(Skill, skill_id, data)
    if not skill:
        return f"Skill not found: {skill_id}"

    # Re-sync FTS with full data
    sync_fts("skill", skill.id, {
        "name": skill.name,
        "description": skill.description,
        "content": skill.content,
        "tags": skill.tags,
        "category": skill.category,
    })
    return f"Updated skill: {skill.name} (id: {skill.id})"


@mcp.tool()
def natrix_delete_skill(skill_id: str) -> str:
    """Delete a skill by ID.

    Args:
        skill_id: The skill's unique ID.
    """
    skill = crud.get_by_id(Skill, skill_id)
    if not skill:
        return f"Skill not found: {skill_id}"

    name = skill.name
    delete_fts("skill", name)
    crud.delete(Skill, skill_id)
    return f"Deleted skill: {name}"
