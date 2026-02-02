"""Dashboard state -- module counts and recent items."""

import reflex as rx

from natrix.models import Skill, Project, Prompt, KnowledgeEntry, Board, AgentSession
from natrix.services import crud


class DashboardState(rx.State):
    """State for the home dashboard."""

    skill_count: int = 0
    project_count: int = 0
    prompt_count: int = 0
    knowledge_count: int = 0
    board_count: int = 0

    recent_items: list[dict] = []
    active_sessions: int = 0

    def load_dashboard(self) -> None:
        """Load all dashboard data."""
        self.skill_count = crud.count(Skill)
        self.project_count = crud.count(Project)
        self.prompt_count = crud.count(Prompt)
        self.knowledge_count = crud.count(KnowledgeEntry)
        self.board_count = crud.count(Board)

        # Active agent sessions
        self.active_sessions = crud.count(AgentSession, filters={"status": "active"})

        # Recent items across modules (last 10 modified)
        items = []
        for skill in crud.list_all(Skill, limit=3, order_by="updated_at"):
            items.append({"type": "skill", "icon": "zap", "name": skill.name, "updated_at": skill.updated_at.strftime("%Y-%m-%d %H:%M") if skill.updated_at else "", "id": skill.id})
        for project in crud.list_all(Project, limit=3, order_by="updated_at"):
            items.append({"type": "project", "icon": "folder", "name": project.name, "updated_at": project.updated_at.strftime("%Y-%m-%d %H:%M") if project.updated_at else "", "id": project.id})
        for prompt in crud.list_all(Prompt, limit=3, order_by="updated_at"):
            items.append({"type": "prompt", "icon": "message-square", "name": prompt.name, "updated_at": prompt.updated_at.strftime("%Y-%m-%d %H:%M") if prompt.updated_at else "", "id": prompt.id})
        for entry in crud.list_all(KnowledgeEntry, limit=3, order_by="updated_at"):
            items.append({"type": "knowledge", "icon": "book-open", "name": entry.title, "updated_at": entry.updated_at.strftime("%Y-%m-%d %H:%M") if entry.updated_at else "", "id": entry.id})

        # Sort by updated_at descending and take top 10
        items.sort(key=lambda x: x["updated_at"], reverse=True)
        self.recent_items = items[:10]
