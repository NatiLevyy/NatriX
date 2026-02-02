"""Seed sample data into NatriX for development and testing.

Usage:
    python scripts/seed_sample_data.py

This populates all modules with realistic sample data.
"""

import sys
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from natrix.models.database import init_db
from natrix.services import crud
from natrix.services.search import sync_fts
from natrix.models import (
    Skill, Project, Prompt, PromptVersion, MCPServer,
    Board, Column, Card, KnowledgeEntry, AgentSession, AgentEvent,
)


def seed_skills() -> None:
    """Seed sample skills."""
    skills = [
        {
            "name": "Python Backend Development",
            "description": "Expert-level Python backend development with FastAPI, SQLAlchemy, and async patterns.",
            "category": "programming",
            "tags": "python,fastapi,sqlalchemy,async",
            "content": "# Python Backend Development\n\nProficient in:\n- FastAPI web framework\n- SQLAlchemy ORM\n- Async/await patterns\n- Pydantic validation\n- Alembic migrations",
            "triggers": "python, backend, api, fastapi",
        },
        {
            "name": "React + TypeScript",
            "description": "Modern React development with TypeScript, hooks, and component patterns.",
            "category": "programming",
            "tags": "react,typescript,frontend,hooks",
            "content": "# React + TypeScript\n\n- Functional components with hooks\n- Type-safe props and state\n- Custom hooks patterns\n- Context API and state management\n- Testing with Jest and RTL",
            "triggers": "react, typescript, frontend, component",
        },
        {
            "name": "Claude Code Integration",
            "description": "Building and configuring MCP servers, hooks, and skills for Claude Code.",
            "category": "ai",
            "tags": "claude,mcp,hooks,skills",
            "content": "# Claude Code Integration\n\n- MCP Server development with FastMCP\n- Hook scripts (PostToolUse, PreToolUse)\n- Skill creation and management\n- Claude Agent SDK usage",
            "triggers": "claude, mcp, hooks, agent",
        },
        {
            "name": "Database Design",
            "description": "Relational database design, optimization, and migration strategies.",
            "category": "data",
            "tags": "sql,sqlite,postgresql,migrations",
            "content": "# Database Design\n\n- Schema design and normalization\n- Index optimization\n- FTS5 full-text search\n- Migration strategies\n- Backup and recovery",
            "triggers": "database, sql, schema, migration",
        },
    ]

    for data in skills:
        skill = crud.create(Skill, data)
        sync_fts("skill", skill.id, data)
        print(f"  Created skill: {skill.name}")


def seed_projects() -> None:
    """Seed sample projects."""
    projects = [
        {
            "name": "NatriX",
            "description": "AI Development Command Center -- web dashboard for managing skills, prompts, and agent observability.",
            "tech_stack": "Python, Reflex, SQLite, FastMCP",
            "status": "active",
            "directory_path": "G:/Projects/NatriX",
            "notes": "Phase 4 Build in progress. Stages 0-3 complete.",
        },
        {
            "name": "AI Agent Framework",
            "description": "Reusable framework for building autonomous AI agents with Claude Agent SDK.",
            "tech_stack": "Python, Claude Agent SDK, MCP",
            "status": "active",
            "directory_path": "G:/Projects/AI-Agents",
            "notes": "Research phase. Exploring orchestration patterns.",
        },
        {
            "name": "Portfolio Website",
            "description": "Personal portfolio showcasing AI projects and skills.",
            "tech_stack": "Next.js, TypeScript, Tailwind CSS",
            "status": "paused",
            "directory_path": "G:/Projects/Portfolio",
            "notes": "Design done. Waiting for content.",
        },
        {
            "name": "Course Notes Processor",
            "description": "Pipeline to process Hebrew University course materials into structured knowledge.",
            "tech_stack": "Python, Whisper, ChromaDB",
            "status": "completed",
            "directory_path": "G:/Projects/CourseProcessor",
            "notes": "Successfully processed ML/DL course materials.",
        },
    ]

    for data in projects:
        project = crud.create(Project, data)
        sync_fts("project", project.id, data)
        print(f"  Created project: {project.name}")


def seed_prompts() -> None:
    """Seed sample prompts."""
    prompts = [
        {
            "name": "Code Review System Prompt",
            "description": "System prompt for thorough code reviews focusing on security and maintainability.",
            "content": "You are a senior code reviewer. Review the provided code for:\n\n1. **Security**: SQL injection, XSS, auth issues\n2. **Performance**: N+1 queries, unnecessary allocations\n3. **Maintainability**: Naming, complexity, DRY\n4. **Testing**: Coverage gaps, edge cases\n\nProvide specific, actionable feedback with code examples.",
            "category": "system_prompt",
            "tags": "code-review,security,quality",
            "version": 1,
        },
        {
            "name": "Research Agent Template",
            "description": "Template prompt for research-focused AI agents.",
            "content": "# Research Agent\n\nYou are a research agent specialized in {{topic}}.\n\n## Process\n1. Search for relevant sources\n2. Extract key findings\n3. Cross-reference information\n4. Produce structured summary\n\n## Output Format\n- Executive summary (2-3 sentences)\n- Key findings (bulleted)\n- Sources (linked)\n- Confidence assessment",
            "category": "template",
            "tags": "research,agent,template",
            "version": 2,
        },
        {
            "name": "Hebrew Explanation Prompt",
            "description": "Meta-prompt for explaining technical concepts in Hebrew.",
            "content": "Explain {{concept}} in Hebrew (עברית). Use:\n- Simple language accessible to beginners\n- Analogies from everyday life\n- Code examples with Hebrew comments\n- Summary at the end with key terms (Hebrew + English)",
            "category": "meta_prompt",
            "tags": "hebrew,explanation,teaching",
            "version": 1,
        },
        {
            "name": "Git Commit Message",
            "description": "Snippet for generating conventional commit messages.",
            "content": "Generate a git commit message following conventional commits format:\n\ntype(scope): description\n\nTypes: feat, fix, docs, refactor, test, chore\nKeep subject line under 72 characters.\nExplain WHY, not WHAT.",
            "category": "snippet",
            "tags": "git,commit,convention",
            "version": 1,
        },
    ]

    for data in prompts:
        prompt = crud.create(Prompt, data)
        # Create initial version
        crud.create(PromptVersion, {
            "prompt_id": prompt.id,
            "version": data["version"],
            "content": data["content"],
        })
        sync_fts("prompt", prompt.id, data)
        print(f"  Created prompt: {prompt.name}")


def seed_knowledge() -> None:
    """Seed sample knowledge entries."""
    entries = [
        {
            "title": "MCP Protocol Overview",
            "content": "# Model Context Protocol (MCP)\n\nMCP allows AI assistants to connect to external tools and data sources.\n\n## Key Concepts\n- **Server**: Exposes tools and resources\n- **Client**: The AI assistant (e.g., Claude Code)\n- **Tools**: Functions the AI can call\n- **Resources**: Data the AI can read\n\n## Transport\n- stdio (local servers)\n- SSE (remote servers)\n\n## Implementation\nUse `mcp` Python SDK with `@mcp.tool()` decorator.",
            "category": "reference",
            "tags": "mcp,protocol,claude",
            "source_url": "https://modelcontextprotocol.io",
        },
        {
            "title": "Reflex Framework Notes",
            "content": "# Reflex Framework\n\nPython full-stack framework that compiles to React/Next.js.\n\n## Key Patterns\n- `rx.State` for server-side state\n- `rx.var` for computed properties\n- `rx.cond()` for conditional rendering\n- `rx.foreach()` for lists\n- `on_mount` for data loading\n\n## Gotchas\n- State must be JSON-serializable\n- Dev mode hot-reload crashes on Windows (use `--env prod`)\n- Use `rx.match()` for multi-condition styling",
            "category": "learning",
            "tags": "reflex,python,framework",
        },
        {
            "title": "FTS5 Full-Text Search in SQLite",
            "content": "# FTS5 Search\n\n## Setup\n```sql\nCREATE VIRTUAL TABLE docs_fts USING fts5(title, content);\n```\n\n## Prefix Matching\n```sql\nSELECT * FROM docs_fts WHERE docs_fts MATCH 'pyth*';\n```\n\n## Ranking\nFTS5 provides `rank` column (lower = better match).\n\n## Tips\n- Use named params with SQLAlchemy text()\n- Wrap in try/except for bad query syntax\n- Sync FTS index on create/update/delete",
            "category": "snippet",
            "tags": "sqlite,fts5,search,sql",
        },
    ]

    for data in entries:
        entry = crud.create(KnowledgeEntry, data)
        sync_fts("knowledge", entry.id, data)
        print(f"  Created knowledge: {entry.title}")


def seed_mcp_servers() -> None:
    """Seed MCP server entries."""
    servers = [
        {
            "name": "NatriX MCP",
            "description": "NatriX command center -- 28 tools for managing skills, projects, prompts, knowledge, and tasks.",
            "command": "python",
            "args": '["--m", "mcp_server.server"]',
            "status": "active",
            "tools_json": '["natrix_search","natrix_list_skills","natrix_create_skill"]',
            "config_source": ".mcp.json",
        },
        {
            "name": "Filesystem MCP",
            "description": "Read and write files on the local filesystem.",
            "command": "npx",
            "args": '["-y", "@anthropic-ai/mcp-filesystem"]',
            "status": "active",
            "tools_json": '["read_file","write_file","list_directory"]',
            "config_source": ".claude/settings.json",
        },
    ]

    for data in servers:
        server = crud.create(MCPServer, data)
        print(f"  Created MCP server: {server.name}")


def seed_tasks() -> None:
    """Seed a sample Kanban board."""
    board = crud.create(Board, {"name": "NatriX Development"})
    print(f"  Created board: {board.name}")

    columns = [
        {"board_id": board.id, "name": "Backlog", "position": 0},
        {"board_id": board.id, "name": "Todo", "position": 1},
        {"board_id": board.id, "name": "In Progress", "position": 2},
        {"board_id": board.id, "name": "Done", "position": 3},
    ]

    col_ids = {}
    for data in columns:
        col = crud.create(Column, data)
        col_ids[data["name"]] = col.id
        print(f"    Column: {col.name}")

    cards = [
        {"column_id": col_ids["Done"], "title": "Setup design system", "description": "LCH colors, typography tokens", "priority": "high", "position": 0},
        {"column_id": col_ids["Done"], "title": "Build layout shell", "description": "Sidebar + topbar + content area", "priority": "high", "position": 1},
        {"column_id": col_ids["Done"], "title": "Database models", "description": "12 SQLModel classes + FTS5", "priority": "high", "position": 2},
        {"column_id": col_ids["Done"], "title": "MCP server", "description": "28 tools via FastMCP", "priority": "high", "position": 3},
        {"column_id": col_ids["Done"], "title": "Module UI pages", "description": "All 7 module pages built", "priority": "high", "position": 4},
        {"column_id": col_ids["Done"], "title": "Agent observability", "description": "Hook pipeline, live feed, USB widget", "priority": "medium", "position": 5},
        {"column_id": col_ids["In Progress"], "title": "Global search", "description": "Ctrl+K search overlay", "priority": "medium", "position": 0},
        {"column_id": col_ids["Todo"], "title": "Sample data script", "description": "Populate realistic data for testing", "priority": "low", "position": 0},
        {"column_id": col_ids["Backlog"], "title": "Export/import data", "description": "JSON export and import functionality", "priority": "low", "position": 0},
        {"column_id": col_ids["Backlog"], "title": "Dashboard charts", "description": "Activity charts and metrics visualization", "priority": "low", "position": 1},
    ]

    for data in cards:
        card = crud.create(Card, data)
        print(f"    Card: {card.title}")


def seed_agent_session() -> None:
    """Seed a sample agent session with events."""
    from datetime import datetime, timezone, timedelta

    now = datetime.now(timezone.utc)

    session = crud.create(AgentSession, {
        "status": "completed",
        "started_at": now - timedelta(hours=1),
        "ended_at": now - timedelta(minutes=5),
        "total_events": 5,
        "summary": "Built observability page with live event feed and USB widget.",
    })
    print(f"  Created session: {session.id}")

    events = [
        {"session_id": session.id, "event_type": "tool_call", "tool_name": "Read", "tool_input": '{"file_path": "natrix/natrix.py"}', "tool_output": "File content...", "status": "success", "timestamp": now - timedelta(minutes=55)},
        {"session_id": session.id, "event_type": "tool_call", "tool_name": "Write", "tool_input": '{"file_path": "natrix/pages/observability.py"}', "tool_output": "Written successfully", "status": "success", "timestamp": now - timedelta(minutes=40)},
        {"session_id": session.id, "event_type": "tool_call", "tool_name": "Grep", "tool_input": '{"pattern": "mcp_status"}', "tool_output": "3 matches found", "status": "success", "timestamp": now - timedelta(minutes=30)},
        {"session_id": session.id, "event_type": "tool_call", "tool_name": "Bash", "tool_input": '{"command": "python -c \\"from natrix.natrix import app\\""}', "tool_output": "App loaded OK", "status": "success", "timestamp": now - timedelta(minutes=15)},
        {"session_id": session.id, "event_type": "tool_call", "tool_name": "Edit", "tool_input": '{"file_path": "natrix/styles.py"}', "tool_output": "File edited", "status": "success", "timestamp": now - timedelta(minutes=8)},
    ]

    for data in events:
        event = crud.create(AgentEvent, data)
        print(f"    Event: {event.tool_name}")


def main():
    print("Initializing database...")
    init_db()

    print("\nSeeding Skills...")
    seed_skills()

    print("\nSeeding Projects...")
    seed_projects()

    print("\nSeeding Prompts...")
    seed_prompts()

    print("\nSeeding Knowledge Base...")
    seed_knowledge()

    print("\nSeeding MCP Servers...")
    seed_mcp_servers()

    print("\nSeeding Task Board...")
    seed_tasks()

    print("\nSeeding Agent Session...")
    seed_agent_session()

    print("\nDone! Sample data has been seeded successfully.")


if __name__ == "__main__":
    main()
