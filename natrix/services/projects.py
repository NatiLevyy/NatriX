"""In-memory project registry for auto-detection.

Projects register on VS Code folder open and send heartbeats.
After a timeout (no heartbeat), they are marked inactive.
"""

import asyncio
import time
from datetime import datetime, timezone
from typing import Dict, List, Optional

_projects: Dict[str, dict] = {}
_checker_task: Optional[asyncio.Task] = None

HEARTBEAT_TIMEOUT = 60  # seconds without heartbeat -> inactive
CHECK_INTERVAL = 15  # seconds between timeout checks


def register_project(name: str, project_dir: str) -> dict:
    """Register or re-activate a project."""
    now = time.time()
    existing = _projects.get(name)
    _projects[name] = {
        "name": name,
        "dir": project_dir,
        "status": "active",
        "last_heartbeat": now,
        "registered_at": existing["registered_at"] if existing else now,
    }
    return _serialize(_projects[name])


def heartbeat(name: str) -> bool:
    """Update heartbeat timestamp for a project."""
    if name not in _projects:
        return False
    _projects[name]["last_heartbeat"] = time.time()
    _projects[name]["status"] = "active"
    return True


def get_all_projects() -> List[dict]:
    """Return all registered projects (active and inactive)."""
    return [_serialize(p) for p in _projects.values()]


def get_active_projects() -> List[dict]:
    """Return only active projects."""
    return [_serialize(p) for p in _projects.values() if p["status"] == "active"]


def check_timeouts() -> List[dict]:
    """Mark projects as inactive if heartbeat timed out. Returns newly-inactive projects."""
    now = time.time()
    newly_inactive = []
    for name, project in _projects.items():
        if project["status"] == "active" and (now - project["last_heartbeat"]) > HEARTBEAT_TIMEOUT:
            project["status"] = "inactive"
            newly_inactive.append(_serialize(project))
    return newly_inactive


def _serialize(project: dict) -> dict:
    """Convert internal project dict to API-friendly format."""
    return {
        "name": project["name"],
        "dir": project["dir"],
        "status": project["status"],
        "last_heartbeat": datetime.fromtimestamp(project["last_heartbeat"], tz=timezone.utc).isoformat(),
        "registered_at": datetime.fromtimestamp(project["registered_at"], tz=timezone.utc).isoformat(),
    }


async def start_timeout_checker(broadcast_fn):
    """Start background loop that checks for timed-out projects.

    Args:
        broadcast_fn: async callable(event_name, project_dict) to broadcast changes.
    """
    global _checker_task
    if _checker_task is not None and not _checker_task.done():
        return  # Already running

    async def _loop():
        while True:
            await asyncio.sleep(CHECK_INTERVAL)
            inactive = check_timeouts()
            for project in inactive:
                try:
                    await broadcast_fn("project:inactive", project)
                except Exception:
                    pass

    _checker_task = asyncio.create_task(_loop())
