"""Projects module state -- CRUD operations and view management."""

import reflex as rx

from natrix.models import Project
from natrix.services import crud
from natrix.services.search import sync_fts, delete_fts


class ProjectsState(rx.State):
    """State for the Projects module."""

    projects: list[dict] = []
    current_project: dict = {}
    total_count: int = 0

    view: str = "list"
    is_loading: bool = False
    search_query: str = ""
    filter_status: str = ""

    # Form
    form_name: str = ""
    form_description: str = ""
    form_tech_stack: str = ""
    form_status: str = "active"
    form_directory_path: str = ""
    form_notes: str = ""
    editing_id: str = ""

    # Delete
    show_delete_dialog: bool = False
    delete_target_id: str = ""
    delete_target_name: str = ""

    def load_projects(self) -> None:
        self.is_loading = True
        filters = {}
        if self.filter_status:
            filters["status"] = self.filter_status

        results = crud.list_all(Project, filters=filters, limit=200)

        if self.search_query:
            q = self.search_query.lower()
            results = [p for p in results if q in p.name.lower() or q in p.description.lower() or q in p.tech_stack.lower()]

        self.projects = [
            {
                "id": p.id,
                "name": p.name,
                "description": p.description,
                "tech_stack": p.tech_stack,
                "status": p.status,
                "directory_path": p.directory_path,
                "updated_at": p.updated_at.strftime("%Y-%m-%d %H:%M") if p.updated_at else "",
            }
            for p in results
        ]
        self.total_count = len(self.projects)
        self.is_loading = False

    def view_project(self, project_id: str) -> None:
        project = crud.get_by_id(Project, project_id)
        if project:
            self.current_project = {
                "id": project.id,
                "name": project.name,
                "description": project.description,
                "tech_stack": project.tech_stack,
                "status": project.status,
                "directory_path": project.directory_path,
                "notes": project.notes,
                "created_at": project.created_at.strftime("%Y-%m-%d %H:%M") if project.created_at else "",
                "updated_at": project.updated_at.strftime("%Y-%m-%d %H:%M") if project.updated_at else "",
            }
            self.view = "detail"

    def open_create_form(self) -> None:
        self.editing_id = ""
        self.form_name = ""
        self.form_description = ""
        self.form_tech_stack = ""
        self.form_status = "active"
        self.form_directory_path = ""
        self.form_notes = ""
        self.view = "form"

    def open_edit_form(self) -> None:
        p = self.current_project
        self.editing_id = p.get("id", "")
        self.form_name = p.get("name", "")
        self.form_description = p.get("description", "")
        self.form_tech_stack = p.get("tech_stack", "")
        self.form_status = p.get("status", "active")
        self.form_directory_path = p.get("directory_path", "")
        self.form_notes = p.get("notes", "")
        self.view = "form"

    def save_project(self) -> None:
        if not self.form_name.strip():
            return
        data = {
            "name": self.form_name.strip(),
            "description": self.form_description.strip(),
            "tech_stack": self.form_tech_stack.strip(),
            "status": self.form_status,
            "directory_path": self.form_directory_path.strip(),
            "notes": self.form_notes,
        }
        if self.editing_id:
            project = crud.update(Project, self.editing_id, data)
        else:
            project = crud.create(Project, data)
        if project:
            sync_fts("project", project.id, data)
            self.view_project(project.id)
        self.load_projects()

    def confirm_delete(self, pid: str, pname: str) -> None:
        self.delete_target_id = pid
        self.delete_target_name = pname
        self.show_delete_dialog = True

    def cancel_delete(self) -> None:
        self.show_delete_dialog = False

    def execute_delete(self) -> None:
        if self.delete_target_id:
            delete_fts("project", self.delete_target_name)
            crud.delete(Project, self.delete_target_id)
            self.show_delete_dialog = False
            self.view = "list"
            self.load_projects()

    def go_back(self) -> None:
        self.view = "list"
        self.load_projects()

    def set_search(self, value: str) -> None:
        self.search_query = value
        self.load_projects()

    def set_filter(self, status: str) -> None:
        self.filter_status = status if status != "all" else ""
        self.load_projects()
