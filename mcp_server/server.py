"""NatriX MCP Server -- exposes NatriX data as tools for Claude Code.

Run with: python -m mcp_server.server
Or via .mcp.json config for Claude Code integration.
"""

import sys
from pathlib import Path

# Add project root to path so we can import natrix modules
_project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(_project_root))

from mcp.server.fastmcp import FastMCP

# Initialize the MCP server
mcp = FastMCP(
    "NatriX",
    instructions="AI Development Command Center -- manage skills, projects, prompts, MCP servers, tasks, and knowledge.",
)

# Import and register all tool modules
from mcp_server.tools import skills  # noqa: F401, E402
from mcp_server.tools import projects  # noqa: F401, E402
from mcp_server.tools import prompts  # noqa: F401, E402
from mcp_server.tools import mcp_servers  # noqa: F401, E402
from mcp_server.tools import tasks  # noqa: F401, E402
from mcp_server.tools import knowledge  # noqa: F401, E402
from mcp_server.tools import search  # noqa: F401, E402


if __name__ == "__main__":
    mcp.run()
