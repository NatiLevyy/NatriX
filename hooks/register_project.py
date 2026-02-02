"""Register current VS Code project with NatriX Observatory.

Called by VS Code task (runOn: folderOpen). Registers the project
on startup, then sends heartbeats every 30s to keep it active.
When VS Code closes or the terminal is killed, heartbeats stop
and the backend marks the project inactive after 60s.

Usage:
    python register_project.py [project_dir]

If project_dir is not provided, uses the current working directory.
"""

import json
import os
import sys
import time
import urllib.request
import urllib.error

NATRIX_API_URL = "http://localhost:8000/api"
HEARTBEAT_INTERVAL = 30  # seconds
INITIAL_RETRY_DELAY = 5  # seconds before retrying if NatriX isn't running yet
MAX_RETRIES = 12  # retry for up to 60s on startup


def _post(endpoint: str, data: dict) -> bool:
    """Send a POST request to NatriX API. Returns True on success."""
    try:
        payload = json.dumps(data).encode("utf-8")
        req = urllib.request.Request(
            f"{NATRIX_API_URL}/{endpoint}",
            data=payload,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req, timeout=5)
        return True
    except Exception:
        return False


def main() -> None:
    project_dir = sys.argv[1] if len(sys.argv) > 1 else os.getcwd()
    project_name = os.path.basename(project_dir.rstrip("/\\"))

    if not project_name:
        project_name = "unknown"

    # Initial registration with retries (NatriX may not be running yet)
    registered = False
    for attempt in range(MAX_RETRIES):
        if _post("projects/register", {
            "project_name": project_name,
            "project_dir": project_dir,
        }):
            registered = True
            break
        time.sleep(INITIAL_RETRY_DELAY)

    if not registered:
        # NatriX is not running, exit silently
        return

    # Heartbeat loop - runs until process is killed (VS Code closes)
    while True:
        time.sleep(HEARTBEAT_INTERVAL)
        _post("projects/heartbeat", {"project_name": project_name})


if __name__ == "__main__":
    main()
