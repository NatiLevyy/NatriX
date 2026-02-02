"""Knowledge Base module state -- CRUD operations."""

import reflex as rx

from natrix.models import KnowledgeEntry
from natrix.services import crud
from natrix.services.search import sync_fts, delete_fts


class KnowledgeState(rx.State):
    """State for the Knowledge Base module."""

    entries: list[dict] = []
    current_entry: dict = {}
    total_count: int = 0

    view: str = "list"
    is_loading: bool = False
    search_query: str = ""
    filter_category: str = ""

    form_title: str = ""
    form_content: str = ""
    form_category: str = ""
    form_tags: str = ""
    form_source_url: str = ""
    editing_id: str = ""

    show_delete_dialog: bool = False
    delete_target_id: str = ""
    delete_target_name: str = ""

    def load_entries(self) -> None:
        self.is_loading = True
        filters = {}
        if self.filter_category:
            filters["category"] = self.filter_category

        results = crud.list_all(KnowledgeEntry, filters=filters, limit=200)

        if self.search_query:
            q = self.search_query.lower()
            results = [e for e in results if q in e.title.lower() or q in e.content.lower() or q in e.tags.lower()]

        self.entries = [
            {
                "id": e.id, "title": e.title,
                "content_preview": e.content[:120].replace("\n", " ") + ("..." if len(e.content) > 120 else ""),
                "category": e.category, "tags": e.tags,
                "source_url": e.source_url,
                "updated_at": e.updated_at.strftime("%Y-%m-%d %H:%M") if e.updated_at else "",
            }
            for e in results
        ]
        self.total_count = len(self.entries)
        self.is_loading = False

    def view_entry(self, entry_id: str) -> None:
        entry = crud.get_by_id(KnowledgeEntry, entry_id)
        if entry:
            self.current_entry = {
                "id": entry.id, "title": entry.title, "content": entry.content,
                "category": entry.category, "tags": entry.tags,
                "source_url": entry.source_url,
                "created_at": entry.created_at.strftime("%Y-%m-%d %H:%M") if entry.created_at else "",
                "updated_at": entry.updated_at.strftime("%Y-%m-%d %H:%M") if entry.updated_at else "",
            }
            self.view = "detail"

    def open_create_form(self) -> None:
        self.editing_id = ""
        self.form_title = ""
        self.form_content = ""
        self.form_category = ""
        self.form_tags = ""
        self.form_source_url = ""
        self.view = "form"

    def open_edit_form(self) -> None:
        e = self.current_entry
        self.editing_id = e.get("id", "")
        self.form_title = e.get("title", "")
        self.form_content = e.get("content", "")
        self.form_category = e.get("category", "")
        self.form_tags = e.get("tags", "")
        self.form_source_url = e.get("source_url", "")
        self.view = "form"

    def save_entry(self) -> None:
        if not self.form_title.strip():
            return
        data = {
            "title": self.form_title.strip(),
            "content": self.form_content,
            "category": self.form_category.strip(),
            "tags": self.form_tags.strip(),
            "source_url": self.form_source_url.strip(),
        }
        if self.editing_id:
            entry = crud.update(KnowledgeEntry, self.editing_id, data)
        else:
            entry = crud.create(KnowledgeEntry, data)
        if entry:
            sync_fts("knowledge", entry.id, data)
            self.view_entry(entry.id)
        self.load_entries()

    def confirm_delete(self, eid: str, ename: str) -> None:
        self.delete_target_id = eid
        self.delete_target_name = ename
        self.show_delete_dialog = True

    def cancel_delete(self) -> None:
        self.show_delete_dialog = False

    def execute_delete(self) -> None:
        if self.delete_target_id:
            delete_fts("knowledge", self.delete_target_name)
            crud.delete(KnowledgeEntry, self.delete_target_id)
            self.show_delete_dialog = False
            self.view = "list"
            self.load_entries()

    def go_back(self) -> None:
        self.view = "list"
        self.load_entries()

    def set_search(self, value: str) -> None:
        self.search_query = value
        self.load_entries()

    def set_filter(self, category: str) -> None:
        self.filter_category = category if category != "all" else ""
        self.load_entries()
