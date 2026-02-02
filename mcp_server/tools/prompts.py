"""MCP tools for Prompts module."""

import mcp_server.db  # noqa: F401

from mcp_server.server import mcp
from natrix.models import Prompt, PromptVersion
from natrix.services import crud
from natrix.services.search import sync_fts, delete_fts


@mcp.tool()
def natrix_list_prompts(
    category: str = "",
    offset: int = 0,
    limit: int = 50,
) -> str:
    """List all prompts, optionally filtered by category.

    Args:
        category: Filter by category (system_prompt|meta_prompt|template|snippet). Empty = all.
        offset: Pagination offset.
        limit: Max results (default 50).
    """
    filters = {}
    if category:
        filters["category"] = category

    prompts = crud.list_all(Prompt, filters=filters, offset=offset, limit=limit)
    if not prompts:
        return "No prompts found."

    lines = [f"Found {len(prompts)} prompt(s):\n"]
    for p in prompts:
        tags = f" [{p.tags}]" if p.tags else ""
        lines.append(f"- **{p.name}** (id: {p.id}) — v{p.version} ({p.category}){tags}")
        if p.description:
            lines.append(f"  {p.description[:100]}")
    return "\n".join(lines)


@mcp.tool()
def natrix_get_prompt(prompt_id: str) -> str:
    """Get a prompt by ID with full content.

    Args:
        prompt_id: The prompt's unique ID.
    """
    prompt = crud.get_by_id(Prompt, prompt_id)
    if not prompt:
        return f"Prompt not found: {prompt_id}"

    return (
        f"# {prompt.name}\n\n"
        f"**ID:** {prompt.id}\n"
        f"**Category:** {prompt.category}\n"
        f"**Version:** {prompt.version}\n"
        f"**Tags:** {prompt.tags}\n"
        f"**Created:** {prompt.created_at}\n"
        f"**Updated:** {prompt.updated_at}\n\n"
        f"## Description\n{prompt.description}\n\n"
        f"## Content\n```\n{prompt.content}\n```"
    )


@mcp.tool()
def natrix_create_prompt(
    name: str,
    content: str = "",
    description: str = "",
    category: str = "template",
    tags: str = "",
) -> str:
    """Create a new prompt.

    Args:
        name: Prompt name (required).
        content: The prompt text.
        description: Short description.
        category: Category (system_prompt|meta_prompt|template|snippet).
        tags: Comma-separated tags.
    """
    data = {
        "name": name,
        "content": content,
        "description": description,
        "category": category,
        "tags": tags,
        "version": 1,
    }
    prompt = crud.create(Prompt, data)
    sync_fts("prompt", prompt.id, data)

    # Save initial version
    crud.create(PromptVersion, {
        "prompt_id": prompt.id,
        "version": 1,
        "content": content,
    })

    return f"Created prompt: {prompt.name} (id: {prompt.id})"


@mcp.tool()
def natrix_update_prompt(
    prompt_id: str,
    name: str = "",
    content: str = "",
    description: str = "",
    category: str = "",
    tags: str = "",
) -> str:
    """Update an existing prompt. Creates a new version if content changes.

    Args:
        prompt_id: The prompt's unique ID (required).
        name: New name.
        content: New content (creates new version).
        description: New description.
        category: New category.
        tags: New tags.
    """
    current = crud.get_by_id(Prompt, prompt_id)
    if not current:
        return f"Prompt not found: {prompt_id}"

    data = {}
    if name:
        data["name"] = name
    if description:
        data["description"] = description
    if category:
        data["category"] = category
    if tags:
        data["tags"] = tags

    # If content changed, create new version
    if content and content != current.content:
        new_version = current.version + 1
        data["content"] = content
        data["version"] = new_version

        crud.create(PromptVersion, {
            "prompt_id": prompt_id,
            "version": new_version,
            "content": content,
        })

    if not data:
        return "No fields to update."

    prompt = crud.update(Prompt, prompt_id, data)
    if not prompt:
        return f"Prompt not found: {prompt_id}"

    sync_fts("prompt", prompt.id, {
        "name": prompt.name,
        "description": prompt.description,
        "content": prompt.content,
        "tags": prompt.tags,
        "category": prompt.category,
    })
    return f"Updated prompt: {prompt.name} v{prompt.version} (id: {prompt.id})"


@mcp.tool()
def natrix_delete_prompt(prompt_id: str) -> str:
    """Delete a prompt and all its versions.

    Args:
        prompt_id: The prompt's unique ID.
    """
    prompt = crud.get_by_id(Prompt, prompt_id)
    if not prompt:
        return f"Prompt not found: {prompt_id}"

    name = prompt.name

    # Delete all versions
    versions = crud.list_all(PromptVersion, filters={"prompt_id": prompt_id}, limit=1000)
    for v in versions:
        crud.delete(PromptVersion, v.id)

    delete_fts("prompt", name)
    crud.delete(Prompt, prompt_id)
    return f"Deleted prompt: {name} ({len(versions)} versions)"
