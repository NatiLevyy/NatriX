"""Prompts module state -- CRUD with version history."""

import reflex as rx

from natrix.models import Prompt, PromptVersion
from natrix.services import crud
from natrix.services.search import sync_fts, delete_fts


class PromptsState(rx.State):
    """State for the Prompts module."""

    prompts: list[dict] = []
    current_prompt: dict = {}
    versions: list[dict] = []
    total_count: int = 0

    view: str = "list"
    is_loading: bool = False
    search_query: str = ""
    filter_category: str = ""

    # Form
    form_name: str = ""
    form_description: str = ""
    form_content: str = ""
    form_category: str = "template"
    form_tags: str = ""
    editing_id: str = ""

    # Delete
    show_delete_dialog: bool = False
    delete_target_id: str = ""
    delete_target_name: str = ""

    def load_prompts(self) -> None:
        self.is_loading = True
        filters = {}
        if self.filter_category:
            filters["category"] = self.filter_category

        results = crud.list_all(Prompt, filters=filters, limit=200)

        if self.search_query:
            q = self.search_query.lower()
            results = [p for p in results if q in p.name.lower() or q in p.description.lower() or q in p.tags.lower()]

        self.prompts = [
            {
                "id": p.id, "name": p.name, "description": p.description,
                "category": p.category, "version": str(p.version),
                "tags": p.tags,
                "updated_at": p.updated_at.strftime("%Y-%m-%d %H:%M") if p.updated_at else "",
            }
            for p in results
        ]
        self.total_count = len(self.prompts)
        self.is_loading = False

    def view_prompt(self, prompt_id: str) -> None:
        prompt = crud.get_by_id(Prompt, prompt_id)
        if prompt:
            self.current_prompt = {
                "id": prompt.id, "name": prompt.name, "description": prompt.description,
                "content": prompt.content, "category": prompt.category,
                "version": str(prompt.version), "tags": prompt.tags,
                "created_at": prompt.created_at.strftime("%Y-%m-%d %H:%M") if prompt.created_at else "",
                "updated_at": prompt.updated_at.strftime("%Y-%m-%d %H:%M") if prompt.updated_at else "",
            }
            # Load versions
            vers = crud.list_all(PromptVersion, filters={"prompt_id": prompt_id}, order_by="version", descending=True, limit=50)
            self.versions = [
                {"id": v.id, "version": str(v.version), "created_at": v.created_at.strftime("%Y-%m-%d %H:%M") if v.created_at else "", "content_preview": v.content[:100] + "..." if len(v.content) > 100 else v.content}
                for v in vers
            ]
            self.view = "detail"

    def open_create_form(self) -> None:
        self.editing_id = ""
        self.form_name = ""
        self.form_description = ""
        self.form_content = ""
        self.form_category = "template"
        self.form_tags = ""
        self.view = "form"

    def open_edit_form(self) -> None:
        p = self.current_prompt
        self.editing_id = p.get("id", "")
        self.form_name = p.get("name", "")
        self.form_description = p.get("description", "")
        self.form_content = p.get("content", "")
        self.form_category = p.get("category", "template")
        self.form_tags = p.get("tags", "")
        self.view = "form"

    def save_prompt(self) -> None:
        if not self.form_name.strip():
            return

        data = {
            "name": self.form_name.strip(),
            "description": self.form_description.strip(),
            "content": self.form_content,
            "category": self.form_category,
            "tags": self.form_tags.strip(),
        }

        if self.editing_id:
            # Check if content changed for versioning
            current = crud.get_by_id(Prompt, self.editing_id)
            if current and self.form_content != current.content:
                new_version = current.version + 1
                data["version"] = new_version
                crud.create(PromptVersion, {
                    "prompt_id": self.editing_id,
                    "version": new_version,
                    "content": self.form_content,
                })
            prompt = crud.update(Prompt, self.editing_id, data)
        else:
            data["version"] = 1
            prompt = crud.create(Prompt, data)
            if prompt:
                crud.create(PromptVersion, {"prompt_id": prompt.id, "version": 1, "content": self.form_content})

        if prompt:
            sync_fts("prompt", prompt.id, data)
            self.view_prompt(prompt.id)
        self.load_prompts()

    def confirm_delete(self, pid: str, pname: str) -> None:
        self.delete_target_id = pid
        self.delete_target_name = pname
        self.show_delete_dialog = True

    def cancel_delete(self) -> None:
        self.show_delete_dialog = False

    def execute_delete(self) -> None:
        if self.delete_target_id:
            versions = crud.list_all(PromptVersion, filters={"prompt_id": self.delete_target_id}, limit=1000)
            for v in versions:
                crud.delete(PromptVersion, v.id)
            delete_fts("prompt", self.delete_target_name)
            crud.delete(Prompt, self.delete_target_id)
            self.show_delete_dialog = False
            self.view = "list"
            self.load_prompts()

    def go_back(self) -> None:
        self.view = "list"
        self.load_prompts()

    def set_search(self, value: str) -> None:
        self.search_query = value
        self.load_prompts()

    def set_filter(self, category: str) -> None:
        self.filter_category = category if category != "all" else ""
        self.load_prompts()
