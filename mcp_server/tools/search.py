"""MCP tool for cross-module FTS5 search."""

import mcp_server.db  # noqa: F401

from mcp_server.server import mcp
from natrix.services.search import search as fts_search


@mcp.tool()
def natrix_search(query: str, modules: str = "", limit: int = 20) -> str:
    """Search across all NatriX modules using full-text search.

    Args:
        query: Search text (supports prefix matching).
        modules: Comma-separated module filter (skill,project,prompt,knowledge). Empty = all.
        limit: Max results (default 20).
    """
    module_list = None
    if modules:
        module_list = [m.strip() for m in modules.split(",") if m.strip()]

    results = fts_search(query, modules=module_list, limit=limit)

    if not results:
        return f'No results found for "{query}".'

    lines = [f'Found {len(results)} result(s) for "{query}":\n']
    for r in results:
        module_icon = {
            "skill": "[Skill]",
            "project": "[Project]",
            "prompt": "[Prompt]",
            "knowledge": "[Knowledge]",
        }.get(r.module, f"[{r.module}]")
        lines.append(f"- {module_icon} **{r.title}** (id: {r.id})")
        if r.excerpt:
            lines.append(f"  {r.excerpt[:120]}")
    return "\n".join(lines)
