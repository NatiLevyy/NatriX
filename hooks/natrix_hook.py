"""NatriX Claude Code hook -- captures PostToolUse events.

This script is called by Claude Code after each tool use.
It reads the event JSON from stdin and sends it to the NatriX API.

Configuration in .claude/settings.json:
{
  "hooks": {
    "PostToolUse": [
      {
        "type": "command",
        "command": "python g:/Projects/NatriX/hooks/natrix_hook.py"
      }
    ]
  }
}

The hook must NEVER block Claude Code. It has a 5-second timeout
and always exits with code 0 regardless of success or failure.
"""

import json
import os
import sys
import urllib.request
import urllib.error

NATRIX_API_URL = "http://localhost:8000/api/events"
TIMEOUT_SECONDS = 5


def main() -> None:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return

        data = json.loads(raw)

        # Extract session_id -- Claude Code may provide it at top level
        # or nested; try multiple paths
        session_id = (
            data.get("session_id")
            or data.get("sessionId")
            or data.get("session", {}).get("id", "")
            if isinstance(data.get("session"), dict)
            else data.get("session_id", "unknown")
        )

        # Extract tool info -- handle both flat and nested formats
        tool = data.get("tool", {})
        if isinstance(tool, dict):
            tool_name = tool.get("name", data.get("tool_name", ""))
            tool_input = tool.get("input", data.get("tool_input", ""))
            tool_output = tool.get("output", data.get("tool_output", ""))
        else:
            tool_name = data.get("tool_name", str(tool) if tool else "")
            tool_input = data.get("tool_input", "")
            tool_output = data.get("tool_output", "")

        # Determine event type
        event_type = data.get("event_type", "tool_call")

        # Determine status
        status = data.get("status", "success")
        if isinstance(tool_output, str) and "error" in tool_output.lower():
            status = "error"

        # Detect project context from working directory
        try:
            project_dir = os.getcwd()
            project_name = os.path.basename(project_dir) if project_dir else "unknown"
        except Exception:
            project_dir = ""
            project_name = "unknown"

        # Build extra_data with project context
        extra_data = {
            "project_dir": project_dir,
            "project_name": project_name,
        }

        # Extract agent context from Task tool calls
        if tool_name == "Task":
            try:
                input_data = json.loads(tool_input) if isinstance(tool_input, str) else tool_input
                if isinstance(input_data, dict):
                    extra_data["agent_context"] = {
                        "subagent_type": input_data.get("subagent_type", "unknown"),
                        "description": input_data.get("description", ""),
                    }
            except Exception:
                pass

        # Build payload
        payload = {
            "session_id": session_id or "unknown",
            "event_type": event_type,
            "tool_name": tool_name,
            "tool_input": tool_input if isinstance(tool_input, str) else json.dumps(tool_input, ensure_ascii=False),
            "tool_output": tool_output if isinstance(tool_output, str) else json.dumps(tool_output, ensure_ascii=False),
            "status": status,
            "extra_data": extra_data,
        }

        # Send to NatriX API
        req = urllib.request.Request(
            NATRIX_API_URL,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        urllib.request.urlopen(req, timeout=TIMEOUT_SECONDS)

    except Exception:
        # Never fail -- Claude Code must not be blocked
        pass


if __name__ == "__main__":
    main()
    sys.exit(0)
