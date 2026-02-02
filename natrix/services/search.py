"""FTS5 full-text search across NatriX modules."""

from dataclasses import dataclass

from sqlmodel import text

from natrix.models.database import engine


@dataclass
class SearchResult:
    """A single search result from any module."""

    module: str  # "skill", "project", "prompt", "knowledge"
    id: str
    title: str
    excerpt: str
    rank: float


# Mapping of module -> (fts_table, source_table, title_column, excerpt_column)
_SEARCH_MODULES = {
    "skill": ("skills_fts", "skill", "name", "description"),
    "project": ("projects_fts", "project", "name", "description"),
    "prompt": ("prompts_fts", "prompt", "name", "description"),
    "knowledge": ("knowledge_fts", "knowledgeentry", "title", "content"),
}


def sync_fts(module: str, record_id: str, data: dict) -> None:
    """Sync a record into its FTS5 index after create/update.

    Args:
        module: Module name ("skill", "project", "prompt", "knowledge").
        record_id: The record's rowid or primary key.
        data: Dict of field values to index.
    """
    if module not in _SEARCH_MODULES:
        return

    fts_table = _SEARCH_MODULES[module][0]
    title_col = _SEARCH_MODULES[module][2]

    # Build column list and named params based on module
    if module == "skill":
        cols = "name, description, content, tags, category"
        params = ":p_name, :p_description, :p_content, :p_tags, :p_category"
        vals = {
            "p_name": data.get("name", ""),
            "p_description": data.get("description", ""),
            "p_content": data.get("content", ""),
            "p_tags": data.get("tags", ""),
            "p_category": data.get("category", ""),
        }
    elif module == "project":
        cols = "name, description, notes, tech_stack"
        params = ":p_name, :p_description, :p_notes, :p_tech_stack"
        vals = {
            "p_name": data.get("name", ""),
            "p_description": data.get("description", ""),
            "p_notes": data.get("notes", ""),
            "p_tech_stack": data.get("tech_stack", ""),
        }
    elif module == "prompt":
        cols = "name, description, content, tags, category"
        params = ":p_name, :p_description, :p_content, :p_tags, :p_category"
        vals = {
            "p_name": data.get("name", ""),
            "p_description": data.get("description", ""),
            "p_content": data.get("content", ""),
            "p_tags": data.get("tags", ""),
            "p_category": data.get("category", ""),
        }
    elif module == "knowledge":
        cols = "title, content, tags, category"
        params = ":p_title, :p_content, :p_tags, :p_category"
        vals = {
            "p_title": data.get("title", ""),
            "p_content": data.get("content", ""),
            "p_tags": data.get("tags", ""),
            "p_category": data.get("category", ""),
        }
    else:
        return

    # Get the title value for delete lookup
    title_param = "p_name" if module != "knowledge" else "p_title"

    with engine.connect() as conn:
        # Delete existing entry if updating
        conn.execute(
            text(f"DELETE FROM {fts_table} WHERE rowid = (SELECT rowid FROM {fts_table} WHERE {title_col} = :title LIMIT 1)"),
            {"title": vals[title_param]},
        )
        # Insert new entry
        conn.execute(
            text(f"INSERT INTO {fts_table}({cols}) VALUES ({params})"),
            vals,
        )
        conn.commit()


def delete_fts(module: str, title: str) -> None:
    """Remove a record from FTS5 index."""
    if module not in _SEARCH_MODULES:
        return

    fts_table = _SEARCH_MODULES[module][0]
    title_col = _SEARCH_MODULES[module][2]

    with engine.connect() as conn:
        conn.execute(
            text(f"DELETE FROM {fts_table} WHERE rowid = (SELECT rowid FROM {fts_table} WHERE {title_col} = :title LIMIT 1)"),
            {"title": title},
        )
        conn.commit()


def search(query: str, *, modules: list[str] | None = None, limit: int = 20) -> list[SearchResult]:
    """Search across modules using FTS5.

    Args:
        query: Search text (supports FTS5 syntax like "word1 word2", "word*").
        modules: List of module names to search. None = search all.
        limit: Maximum total results.

    Returns:
        List of SearchResult sorted by relevance (rank).
    """
    if not query or not query.strip():
        return []

    # Build FTS5 query: each word gets prefix matching with *
    # "python expert" becomes "python* expert*" (AND by default)
    safe_query = query.strip().replace('"', '')
    words = safe_query.split()
    fts_query = " ".join(f"{w}*" for w in words if w)

    target_modules = modules or list(_SEARCH_MODULES.keys())
    results: list[SearchResult] = []

    per_module_limit = max(limit // len(target_modules), 5)

    with engine.connect() as conn:
        for module_name in target_modules:
            if module_name not in _SEARCH_MODULES:
                continue

            fts_table, source_table, title_col, excerpt_col = _SEARCH_MODULES[module_name]

            sql = text(
                f"SELECT {title_col}, {excerpt_col}, rank "
                f"FROM {fts_table} "
                f"WHERE {fts_table} MATCH :query "
                f"ORDER BY rank "
                f"LIMIT :limit"
            )

            try:
                rows = conn.execute(sql, {"query": fts_query, "limit": per_module_limit}).fetchall()
            except Exception:
                # If FTS query fails (bad syntax), try simpler match
                continue

            # Now look up the actual record IDs from the source table
            for row in rows:
                title_val = row[0]
                excerpt_val = row[1]
                rank_val = row[2]

                # Get the actual record ID
                id_sql = text(
                    f"SELECT id FROM {source_table} WHERE {title_col} = :title LIMIT 1"
                )
                id_row = conn.execute(id_sql, {"title": title_val}).fetchone()
                record_id = id_row[0] if id_row else ""

                # Truncate excerpt
                excerpt = str(excerpt_val or "")
                if len(excerpt) > 200:
                    excerpt = excerpt[:200] + "..."

                results.append(
                    SearchResult(
                        module=module_name,
                        id=record_id,
                        title=str(title_val),
                        excerpt=excerpt,
                        rank=float(rank_val),
                    )
                )

    # Sort all results by rank (lower = better in FTS5)
    results.sort(key=lambda r: r.rank)
    return results[:limit]
