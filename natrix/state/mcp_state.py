"""MCP Servers module state."""

import reflex as rx

from natrix.models import MCPServer
from natrix.services import crud


class MCPState(rx.State):
    """State for the MCP Servers module."""

    servers: list[dict] = []
    current_server: dict = {}
    total_count: int = 0
    view: str = "list"

    # Form
    form_name: str = ""
    form_description: str = ""
    form_command: str = ""
    form_args: str = ""
    form_env_vars: str = ""
    form_config_source: str = ""
    editing_id: str = ""

    def load_servers(self) -> None:
        results = crud.list_all(MCPServer, limit=100)
        self.servers = [
            {
                "id": s.id, "name": s.name, "description": s.description,
                "command": s.command, "status": s.status,
                "tools_json": s.tools_json,
                "tool_count": str(len(s.tools_json.split(","))) if s.tools_json else "0",
                "updated_at": s.updated_at.strftime("%Y-%m-%d %H:%M") if s.updated_at else "",
            }
            for s in results
        ]
        self.total_count = len(self.servers)

    def view_server(self, server_id: str) -> None:
        server = crud.get_by_id(MCPServer, server_id)
        if server:
            self.current_server = {
                "id": server.id, "name": server.name, "description": server.description,
                "command": server.command, "args": server.args,
                "env_vars": server.env_vars, "status": server.status,
                "tools_json": server.tools_json, "config_source": server.config_source,
                "created_at": server.created_at.strftime("%Y-%m-%d %H:%M") if server.created_at else "",
                "updated_at": server.updated_at.strftime("%Y-%m-%d %H:%M") if server.updated_at else "",
            }
            self.view = "detail"

    def open_edit_form(self) -> None:
        s = self.current_server
        self.editing_id = s.get("id", "")
        self.form_name = s.get("name", "")
        self.form_description = s.get("description", "")
        self.form_command = s.get("command", "")
        self.form_args = s.get("args", "")
        self.form_env_vars = s.get("env_vars", "")
        self.form_config_source = s.get("config_source", "")
        self.view = "form"

    def save_server(self) -> None:
        if not self.editing_id:
            return
        data = {}
        if self.form_name:
            data["name"] = self.form_name.strip()
        if self.form_description:
            data["description"] = self.form_description.strip()
        if self.form_command:
            data["command"] = self.form_command.strip()
        if self.form_args:
            data["args"] = self.form_args.strip()
        if self.form_env_vars:
            data["env_vars"] = self.form_env_vars.strip()
        if self.form_config_source:
            data["config_source"] = self.form_config_source.strip()
        if data:
            crud.update(MCPServer, self.editing_id, data)
        self.view_server(self.editing_id)
        self.load_servers()

    def go_back(self) -> None:
        self.view = "list"
        self.load_servers()
