"""Skills module state -- CRUD operations and view management."""

from datetime import datetime

import reflex as rx

from natrix.models import Skill
from natrix.services import crud
from natrix.services.search import sync_fts, delete_fts


class SkillsState(rx.State):
    """State for the Skills module."""

    # Data
    skills: list[dict] = []
    current_skill: dict = {}
    total_count: int = 0

    # View state
    view: str = "list"  # "list" | "detail" | "form"
    is_loading: bool = False
    search_query: str = ""
    filter_category: str = ""

    # Form state
    form_name: str = ""
    form_description: str = ""
    form_content: str = ""
    form_category: str = ""
    form_tags: str = ""
    form_triggers: str = ""
    form_file_path: str = ""
    editing_id: str = ""

    # Delete confirmation
    show_delete_dialog: bool = False
    delete_target_id: str = ""
    delete_target_name: str = ""

    def load_skills(self) -> None:
        """Load skills list from database."""
        self.is_loading = True
        filters = {}
        if self.filter_category:
            filters["category"] = self.filter_category

        results = crud.list_all(Skill, filters=filters, limit=200)

        # Apply search filter client-side for responsiveness
        if self.search_query:
            q = self.search_query.lower()
            results = [
                s for s in results
                if q in s.name.lower()
                or q in s.description.lower()
                or q in s.tags.lower()
                or q in s.category.lower()
            ]

        self.skills = [
            {
                "id": s.id,
                "name": s.name,
                "description": s.description,
                "category": s.category,
                "tags": s.tags,
                "triggers": s.triggers,
                "updated_at": s.updated_at.strftime("%Y-%m-%d %H:%M") if s.updated_at else "",
            }
            for s in results
        ]
        self.total_count = len(self.skills)
        self.is_loading = False

    def view_skill(self, skill_id: str) -> None:
        """Open skill detail view."""
        skill = crud.get_by_id(Skill, skill_id)
        if skill:
            self.current_skill = {
                "id": skill.id,
                "name": skill.name,
                "description": skill.description,
                "content": skill.content,
                "category": skill.category,
                "tags": skill.tags,
                "triggers": skill.triggers,
                "file_path": skill.file_path,
                "created_at": skill.created_at.strftime("%Y-%m-%d %H:%M") if skill.created_at else "",
                "updated_at": skill.updated_at.strftime("%Y-%m-%d %H:%M") if skill.updated_at else "",
            }
            self.view = "detail"

    def open_create_form(self) -> None:
        """Open empty form for creating a new skill."""
        self.editing_id = ""
        self.form_name = ""
        self.form_description = ""
        self.form_content = ""
        self.form_category = ""
        self.form_tags = ""
        self.form_triggers = ""
        self.form_file_path = ""
        self.view = "form"

    def open_edit_form(self) -> None:
        """Open form pre-filled with current skill data."""
        s = self.current_skill
        self.editing_id = s.get("id", "")
        self.form_name = s.get("name", "")
        self.form_description = s.get("description", "")
        self.form_content = s.get("content", "")
        self.form_category = s.get("category", "")
        self.form_tags = s.get("tags", "")
        self.form_triggers = s.get("triggers", "")
        self.form_file_path = s.get("file_path", "")
        self.view = "form"

    def save_skill(self) -> None:
        """Save skill (create or update)."""
        if not self.form_name.strip():
            return

        data = {
            "name": self.form_name.strip(),
            "description": self.form_description.strip(),
            "content": self.form_content,
            "category": self.form_category.strip(),
            "tags": self.form_tags.strip(),
            "triggers": self.form_triggers.strip(),
            "file_path": self.form_file_path.strip(),
        }

        if self.editing_id:
            skill = crud.update(Skill, self.editing_id, data)
        else:
            skill = crud.create(Skill, data)

        if skill:
            sync_fts("skill", skill.id, data)
            self.view_skill(skill.id)

        self.load_skills()

    def confirm_delete(self, skill_id: str, skill_name: str) -> None:
        """Show delete confirmation dialog."""
        self.delete_target_id = skill_id
        self.delete_target_name = skill_name
        self.show_delete_dialog = True

    def cancel_delete(self) -> None:
        """Cancel delete."""
        self.show_delete_dialog = False
        self.delete_target_id = ""
        self.delete_target_name = ""

    def execute_delete(self) -> None:
        """Perform the deletion."""
        if self.delete_target_id:
            delete_fts("skill", self.delete_target_name)
            crud.delete(Skill, self.delete_target_id)
            self.show_delete_dialog = False
            self.delete_target_id = ""
            self.delete_target_name = ""
            self.view = "list"
            self.load_skills()

    def go_back(self) -> None:
        """Return to list view."""
        self.view = "list"
        self.load_skills()

    def set_search(self, value: str) -> None:
        """Update search query and reload."""
        self.search_query = value
        self.load_skills()

    def set_filter(self, category: str) -> None:
        """Update category filter and reload."""
        self.filter_category = category if category != "all" else ""
        self.load_skills()
