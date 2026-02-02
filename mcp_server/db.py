"""Shared database access for MCP server tools."""

import sys
from pathlib import Path

# Ensure project root is in path
_project_root = Path(__file__).resolve().parent.parent
if str(_project_root) not in sys.path:
    sys.path.insert(0, str(_project_root))

from natrix.models.database import init_db

# Initialize DB on import
init_db()
