"""Project detection from event metadata."""

import os


def detect_project(extra_data: dict) -> str:
    """Extract project name from event metadata.

    Priority:
    1. extra_data["project_name"] (flat or nested under project_context)
    2. extra_data["project_dir"] -> extract last directory name
    3. Fallback: "unknown"
    """
    if not isinstance(extra_data, dict):
        return "unknown"

    # Support legacy nested format under "project_context"
    ctx = extra_data.get("project_context", {})
    if not isinstance(ctx, dict):
        ctx = {}

    # 1. Explicit project_name (flat or nested)
    project_name = extra_data.get("project_name", "") or ctx.get("project_name", "")
    if project_name and project_name != "unknown":
        return project_name

    # 2. Extract from project_dir path (flat or nested)
    project_dir = extra_data.get("project_dir", "") or ctx.get("project_dir", "")
    if project_dir:
        return os.path.basename(project_dir.rstrip("/\\")) or "unknown"

    # 3. Fallback
    return "unknown"
