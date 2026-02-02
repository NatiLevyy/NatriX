#!/usr/bin/env python3
"""
Test script for NatriX Observatory.

Simulates a realistic multi-agent session by POSTing events to the backend API.
This creates a realistic sequence of agent events that Observatory can visualize
in all 4 views (Hive, Constellation, Flow Board, Timeline).

Usage:
    python test-events.py [--url http://localhost:8000]
"""

import argparse
import json
import time
import uuid
import sys
from datetime import datetime, timezone

try:
    import requests
except ImportError:
    print("Error: 'requests' package is required.")
    print("Install it with: pip install requests")
    sys.exit(1)


DEFAULT_URL = "http://localhost:8000"

# Tool call simulations with realistic inputs/outputs
TOOL_EVENTS = [
    {
        "tool_name": "Read",
        "tool_input": '{"file_path": "/src/app/page.tsx"}',
        "tool_output": '{"content": "import React from \\"react\\";\\n..."}',
        "status": "success",
        "event_type": "tool_result",
        "duration_ms": 45,
    },
    {
        "tool_name": "Grep",
        "tool_input": '{"pattern": "useEffect", "path": "/src"}',
        "tool_output": '{"matches": ["src/app/page.tsx:12", "src/hooks/use-auth.ts:8"]}',
        "status": "success",
        "event_type": "tool_result",
        "duration_ms": 120,
    },
    {
        "tool_name": "Glob",
        "tool_input": '{"pattern": "**/*.tsx", "path": "/src/components"}',
        "tool_output": '{"files": ["button.tsx", "card.tsx", "modal.tsx", "nav.tsx"]}',
        "status": "success",
        "event_type": "tool_result",
        "duration_ms": 30,
    },
    {
        "tool_name": "Edit",
        "tool_input": '{"file_path": "/src/app/page.tsx", "old_string": "return null", "new_string": "return <div>Hello</div>"}',
        "tool_output": '{"success": true}',
        "status": "success",
        "event_type": "tool_result",
        "duration_ms": 15,
    },
    {
        "tool_name": "Write",
        "tool_input": '{"file_path": "/src/components/header.tsx", "content": "export function Header() { ... }"}',
        "tool_output": '{"success": true}',
        "status": "success",
        "event_type": "tool_result",
        "duration_ms": 20,
    },
    {
        "tool_name": "Bash",
        "tool_input": '{"command": "npm run build"}',
        "tool_output": '{"stdout": "Build completed successfully.\\n2 warnings.", "exit_code": 0}',
        "status": "success",
        "event_type": "tool_result",
        "duration_ms": 4500,
    },
    {
        "tool_name": "Bash",
        "tool_input": '{"command": "npm test -- --run"}',
        "tool_output": '{"stdout": "Tests: 12 passed, 1 failed", "exit_code": 1}',
        "status": "error",
        "event_type": "tool_result",
        "duration_ms": 8200,
    },
    {
        "tool_name": "WebSearch",
        "tool_input": '{"query": "React 19 useTransition best practices"}',
        "tool_output": '{"results": [{"title": "React 19 Guide", "url": "https://react.dev/blog/..."}]}',
        "status": "success",
        "event_type": "tool_result",
        "duration_ms": 1200,
    },
    {
        "tool_name": "Read",
        "tool_input": '{"file_path": "/package.json"}',
        "tool_output": '{"content": "{\\"name\\": \\"my-app\\", \\"version\\": \\"1.0.0\\"}"}',
        "status": "success",
        "event_type": "tool_result",
        "duration_ms": 12,
    },
    {
        "tool_name": "Grep",
        "tool_input": '{"pattern": "TODO|FIXME|HACK", "path": "/src"}',
        "tool_output": '{"matches": ["src/utils.ts:45: // TODO: refactor this", "src/api.ts:12: // FIXME: error handling"]}',
        "status": "success",
        "event_type": "tool_result",
        "duration_ms": 85,
    },
]


def post_event(base_url: str, event: dict) -> bool:
    """Post a single event to the backend API."""
    try:
        resp = requests.post(
            f"{base_url}/api/events",
            json=event,
            timeout=5,
        )
        if resp.status_code in (200, 201):
            return True
        print(f"  Warning: status {resp.status_code}: {resp.text[:100]}")
        return False
    except requests.exceptions.ConnectionError:
        print(f"  Error: Cannot connect to {base_url}")
        return False
    except Exception as e:
        print(f"  Error: {e}")
        return False


def make_event(
    session_id: str,
    span_id: str,
    project_name: str,
    tool_event: dict,
) -> dict:
    """Create a full event payload."""
    return {
        "event_id": str(uuid.uuid4()),
        "session_id": session_id,
        "span_id": span_id,
        "project_name": project_name,
        "tool_name": tool_event["tool_name"],
        "tool_input": tool_event["tool_input"],
        "tool_output": tool_event["tool_output"],
        "status": tool_event["status"],
        "event_type": tool_event["event_type"],
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "duration_ms": tool_event["duration_ms"],
    }


def make_span_start(
    session_id: str,
    span_id: str,
    parent_span_id: str | None,
    agent_type: str,
    project_name: str,
) -> dict:
    """Create a span start payload."""
    return {
        "event_id": str(uuid.uuid4()),
        "session_id": session_id,
        "span_id": span_id,
        "parent_span_id": parent_span_id,
        "agent_type": agent_type,
        "project_name": project_name,
        "event_type": "span_start",
        "tool_name": "System",
        "tool_input": json.dumps({"action": "span_start", "agent_type": agent_type}),
        "tool_output": "",
        "status": "success",
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "duration_ms": None,
    }


def make_span_end(
    session_id: str,
    span_id: str,
    project_name: str,
    status: str = "completed",
) -> dict:
    """Create a span end payload."""
    return {
        "event_id": str(uuid.uuid4()),
        "session_id": session_id,
        "span_id": span_id,
        "project_name": project_name,
        "event_type": "span_end",
        "tool_name": "System",
        "tool_input": json.dumps({"action": "span_end", "status": status}),
        "tool_output": "",
        "status": status,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "duration_ms": None,
    }


def run_simulation(base_url: str):
    """Run the full simulation sequence."""
    session_id = str(uuid.uuid4())[:8]
    project_name = "NatriX"
    main_span_id = str(uuid.uuid4())

    print(f"=== NatriX Observatory Test Events ===")
    print(f"Backend:    {base_url}")
    print(f"Session:    {session_id}")
    print(f"Project:    {project_name}")
    print()

    # Verify backend is running
    print("[1/7] Checking backend connection...")
    try:
        resp = requests.get(f"{base_url}/api/events", timeout=3)
        print(f"  Backend responding (status {resp.status_code})")
    except requests.exceptions.ConnectionError:
        print(f"  ERROR: Cannot connect to {base_url}")
        print(f"  Make sure the NatriX backend is running.")
        sys.exit(1)
    print()

    # Step 1: Session start - main agent span
    print("[2/7] Starting main agent session...")
    event = make_span_start(session_id, main_span_id, None, "main", project_name)
    if not post_event(base_url, event):
        print("  Failed to post span_start. Continuing anyway...")
    print(f"  Main span: {main_span_id[:8]}...")
    time.sleep(0.5)

    # Step 2: Main agent events (Read, Grep, Glob)
    print("[3/7] Sending main agent tool events...")
    for i, tool_evt in enumerate(TOOL_EVENTS[:3]):
        event = make_event(session_id, main_span_id, project_name, tool_evt)
        ok = post_event(base_url, event)
        status = "ok" if ok else "FAIL"
        print(f"  [{status}] {tool_evt['tool_name']} ({tool_evt['duration_ms']}ms)")
        time.sleep(0.8)
    print()

    # Step 3: Task tool call -> sub-agent spawn (Explore)
    print("[4/7] Spawning sub-agent (Explore)...")
    sub_span_id_1 = str(uuid.uuid4())
    event = make_span_start(session_id, sub_span_id_1, main_span_id, "explore", project_name)
    post_event(base_url, event)
    print(f"  Explore span: {sub_span_id_1[:8]}...")
    time.sleep(1.0)

    # Step 4: Sub-agent events
    print("[5/7] Sending sub-agent events...")
    for tool_evt in TOOL_EVENTS[3:6]:
        event = make_event(session_id, sub_span_id_1, project_name, tool_evt)
        ok = post_event(base_url, event)
        status = "ok" if ok else "FAIL"
        print(f"  [{status}] {tool_evt['tool_name']} ({tool_evt['duration_ms']}ms)")
        time.sleep(1.2)

    # Spawn a second sub-agent (plan)
    sub_span_id_2 = str(uuid.uuid4())
    event = make_span_start(session_id, sub_span_id_2, main_span_id, "plan", project_name)
    post_event(base_url, event)
    print(f"  Plan span: {sub_span_id_2[:8]}...")
    time.sleep(0.5)

    for tool_evt in TOOL_EVENTS[8:10]:
        event = make_event(session_id, sub_span_id_2, project_name, tool_evt)
        ok = post_event(base_url, event)
        status = "ok" if ok else "FAIL"
        print(f"  [{status}] {tool_evt['tool_name']} ({tool_evt['duration_ms']}ms)")
        time.sleep(0.7)

    # Complete plan sub-agent
    event = make_span_end(session_id, sub_span_id_2, project_name, "completed")
    post_event(base_url, event)
    print(f"  Plan sub-agent completed.")
    time.sleep(0.5)
    print()

    # Step 5: Complete explore sub-agent
    print("[6/7] Completing sub-agent (Explore)...")
    event = make_span_end(session_id, sub_span_id_1, project_name, "completed")
    post_event(base_url, event)
    print(f"  Explore sub-agent completed.")
    time.sleep(1.0)

    # Step 6: More main agent events + error
    print("[7/7] Sending remaining main agent events...")
    for tool_evt in TOOL_EVENTS[6:8]:
        event = make_event(session_id, main_span_id, project_name, tool_evt)
        ok = post_event(base_url, event)
        label = "ERROR" if tool_evt["status"] == "error" else "ok"
        print(f"  [{label}] {tool_evt['tool_name']} ({tool_evt['duration_ms']}ms)")
        time.sleep(1.5)

    # Complete main agent
    event = make_span_end(session_id, main_span_id, project_name, "completed")
    post_event(base_url, event)
    print(f"  Main agent completed.")
    print()

    print("=== Simulation Complete ===")
    print(f"Total spans: 3 (1 main + 2 sub-agents)")
    print(f"Total events: ~{len(TOOL_EVENTS)}")
    print()
    print("Open Observatory at http://localhost:3001 to see the results.")
    print("Or view inside NatriX at http://localhost:3000/observability")


def main():
    parser = argparse.ArgumentParser(
        description="Simulate agent events for NatriX Observatory testing"
    )
    parser.add_argument(
        "--url",
        default=DEFAULT_URL,
        help=f"Backend API base URL (default: {DEFAULT_URL})",
    )
    args = parser.parse_args()
    run_simulation(args.url)


if __name__ == "__main__":
    main()
