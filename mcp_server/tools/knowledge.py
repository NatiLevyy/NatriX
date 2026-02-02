"""MCP tools for Knowledge Base module."""

import mcp_server.db  # noqa: F401

from mcp_server.server import mcp
from natrix.models import KnowledgeEntry
from natrix.services import crud
from natrix.services.search import sync_fts, delete_fts


@mcp.tool()
def natrix_list_knowledge(
    category: str = "",
    offset: int = 0,
    limit: int = 50,
) -> str:
    """List knowledge base entries, optionally filtered by category.

    Args:
        category: Filter by category (note|reference|learning|snippet). Empty = all.
        offset: Pagination offset.
        limit: Max results (default 50).
    """
    filters = {}
    if category:
        filters["category"] = category

    entries = crud.list_all(KnowledgeEntry, filters=filters, offset=offset, limit=limit)
    if not entries:
        return "No knowledge entries found."

    lines = [f"Found {len(entries)} entry/entries:\n"]
    for e in entries:
        tags = f" [{e.tags}]" if e.tags else ""
        lines.append(f"- **{e.title}** (id: {e.id}) — {e.category or 'none'}{tags}")
        if e.content:
            excerpt = e.content[:100].replace("\n", " ")
            lines.append(f"  {excerpt}")
    return "\n".join(lines)


@mcp.tool()
def natrix_get_knowledge(entry_id: str) -> str:
    """Get a knowledge entry by ID with full content.

    Args:
        entry_id: The entry's unique ID.
    """
    entry = crud.get_by_id(KnowledgeEntry, entry_id)
    if not entry:
        return f"Knowledge entry not found: {entry_id}"

    return (
        f"# {entry.title}\n\n"
        f"**ID:** {entry.id}\n"
        f"**Category:** {entry.category}\n"
        f"**Tags:** {entry.tags}\n"
        f"**Source URL:** {entry.source_url}\n"
        f"**Created:** {entry.created_at}\n"
        f"**Updated:** {entry.updated_at}\n\n"
        f"## Content\n{entry.content}"
    )


@mcp.tool()
def natrix_create_knowledge(
    title: str,
    content: str = "",
    category: str = "",
    tags: str = "",
    source_url: str = "",
) -> str:
    """Create a new knowledge base entry.

    Args:
        title: Entry title (required).
        content: Markdown content.
        category: Category (note|reference|learning|snippet).
        tags: Comma-separated tags.
        source_url: Source URL if applicable.
    """
    data = {
        "title": title,
        "content": content,
        "category": category,
        "tags": tags,
        "source_url": source_url,
    }
    entry = crud.create(KnowledgeEntry, data)
    sync_fts("knowledge", entry.id, data)
    return f"Created knowledge entry: {entry.title} (id: {entry.id})"


@mcp.tool()
def natrix_update_knowledge(
    entry_id: str,
    title: str = "",
    content: str = "",
    category: str = "",
    tags: str = "",
    source_url: str = "",
) -> str:
    """Update a knowledge base entry. Only provided fields are updated.

    Args:
        entry_id: The entry's unique ID (required).
        title: New title.
        content: New content.
        category: New category.
        tags: New tags.
        source_url: New source URL.
    """
    data = {}
    if title:
        data["title"] = title
    if content:
        data["content"] = content
    if category:
        data["category"] = category
    if tags:
        data["tags"] = tags
    if source_url:
        data["source_url"] = source_url

    if not data:
        return "No fields to update."

    entry = crud.update(KnowledgeEntry, entry_id, data)
    if not entry:
        return f"Knowledge entry not found: {entry_id}"

    sync_fts("knowledge", entry.id, {
        "title": entry.title,
        "content": entry.content,
        "tags": entry.tags,
        "category": entry.category,
    })
    return f"Updated knowledge entry: {entry.title} (id: {entry.id})"
