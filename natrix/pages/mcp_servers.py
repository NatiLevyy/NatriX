"""MCP Servers page -- card list and detail view."""

import reflex as rx

from natrix.state.app_state import AppState
from natrix.state.mcp_state import MCPState

def _t(en: str, he: str) -> rx.Component:
    return rx.cond(AppState.language == "he", he, en)

_card_style = {"backgroundColor": "var(--bg-secondary)", "border": "1px solid var(--border-subtle)", "borderRadius": "8px", "padding": "16px"}
_btn_primary = {"backgroundColor": "var(--accent)", "color": "white", "borderRadius": "6px", "padding": "8px 16px", "fontSize": "13px", "fontWeight": "500", "cursor": "pointer", "border": "none", "_hover": {"opacity": "0.9"}}
_btn_secondary = {"backgroundColor": "transparent", "color": "var(--text-primary)", "borderRadius": "6px", "padding": "8px 16px", "fontSize": "13px", "fontWeight": "500", "cursor": "pointer", "border": "1px solid var(--border-subtle)", "_hover": {"backgroundColor": "var(--bg-tertiary)"}}
_btn_ghost = {"backgroundColor": "transparent", "color": "var(--text-secondary)", "borderRadius": "6px", "padding": "6px 12px", "fontSize": "13px", "cursor": "pointer", "border": "none", "_hover": {"backgroundColor": "var(--bg-tertiary)", "color": "var(--text-primary)"}}
_input_style = {"backgroundColor": "var(--bg-primary)", "border": "1px solid var(--border-subtle)", "borderRadius": "6px", "padding": "8px 12px", "fontSize": "14px", "color": "var(--text-primary)", "width": "100%", "_focus": {"borderColor": "var(--accent)", "outline": "none"}}
_label_style = {"fontSize": "12px", "fontWeight": "500", "color": "var(--text-secondary)", "marginBottom": "4px"}


def _status_dot(status: rx.Var) -> rx.Component:
    return rx.box(style={"width": "8px", "height": "8px", "borderRadius": "50%", "backgroundColor": rx.match(status, ("connected", "var(--success)"), ("disconnected", "var(--text-muted)"), ("error", "var(--error)"), "var(--text-muted)")})


def _server_card(server: dict) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(_status_dot(server["status"]), rx.text(server["name"], style={"fontWeight": "500", "color": "var(--text-primary)", "fontSize": "14px"}), rx.spacer(), rx.text(server["status"], style={"fontSize": "11px", "color": "var(--text-muted)"}), width="100%", align="center", spacing="2"),
            rx.cond(server["description"] != "", rx.text(server["description"], style={"color": "var(--text-muted)", "fontSize": "12px"}), rx.fragment()),
            rx.hstack(rx.cond(server["command"] != "", rx.text(server["command"], style={"fontSize": "11px", "color": "var(--text-secondary)", "fontFamily": "var(--font-mono)"}), rx.fragment()), rx.spacer(), rx.text(server["tool_count"].to(str) + " tools", style={"fontSize": "11px", "color": "var(--text-muted)"}), width="100%", align="center"),
            spacing="2",
        ),
        on_click=MCPState.view_server(server["id"]),
        style={**_card_style, "cursor": "pointer", "_hover": {"borderColor": "var(--accent-subtle-border)"}},
    )


def _empty_state() -> rx.Component:
    return rx.center(rx.vstack(rx.image(src=rx.cond(AppState.is_dark, "/logos/icon-transparent.svg", "/logos/icon-transparent-dark.svg"), width="48px", height="48px", style={"opacity": "0.25"}), rx.text(_t("No MCP servers configured.", "לא הוגדרו שרתי MCP."), style={"color": "var(--text-muted)", "fontSize": "14px"}), spacing="3", align="center", style={"padding": "60px 0"}), style={"width": "100%"})


def _list_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(rx.heading(_t("MCP Servers", "שרתי MCP"), size="6", weight="bold", style={"color": "var(--text-primary)"}), rx.spacer(), width="100%", align="center"),
        rx.cond(MCPState.total_count > 0, rx.box(rx.foreach(MCPState.servers, _server_card), style={"display": "grid", "gridTemplateColumns": "repeat(auto-fill, minmax(280px, 1fr))", "gap": "12px", "width": "100%"}), _empty_state()),
        spacing="4", width="100%",
    )


def _detail_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(rx.el.button(rx.hstack(rx.icon(tag="arrow-left", size=14), _t("Back", "חזרה"), spacing="2", align="center"), on_click=MCPState.go_back, style=_btn_ghost), rx.spacer(), rx.el.button(rx.hstack(rx.icon(tag="pencil", size=14), _t("Edit", "עריכה"), spacing="2", align="center"), on_click=MCPState.open_edit_form, style=_btn_secondary), width="100%", align="center"),
        rx.hstack(_status_dot(MCPState.current_server["status"]), rx.heading(MCPState.current_server["name"], size="7", weight="bold", style={"color": "var(--text-primary)"}), spacing="2", align="center"),
        rx.cond(MCPState.current_server["description"] != "", rx.text(MCPState.current_server["description"], style={"color": "var(--text-secondary)", "fontSize": "14px"}), rx.fragment()),
        rx.box(rx.vstack(
            rx.hstack(rx.text(_t("Command:", "פקודה:"), style=_label_style), rx.text(MCPState.current_server["command"], style={"fontSize": "13px", "fontFamily": "var(--font-mono)", "color": "var(--text-primary)"}), spacing="2"),
            rx.hstack(rx.text(_t("Args:", "פרמטרים:"), style=_label_style), rx.text(MCPState.current_server["args"], style={"fontSize": "13px", "fontFamily": "var(--font-mono)", "color": "var(--text-primary)"}), spacing="2"),
            rx.hstack(rx.text(_t("Config:", "הגדרות:"), style=_label_style), rx.text(MCPState.current_server["config_source"], style={"fontSize": "13px", "fontFamily": "var(--font-mono)", "color": "var(--text-primary)"}), spacing="2"),
            spacing="2",
        ), style={**_card_style, "padding": "16px"}),
        rx.cond(MCPState.current_server["tools_json"] != "", rx.vstack(rx.heading(_t("Discovered Tools", "כלים שנמצאו"), size="4", weight="medium", style={"color": "var(--text-primary)"}), rx.box(rx.el.pre(MCPState.current_server["tools_json"], style={"fontSize": "12px", "fontFamily": "var(--font-mono)", "color": "var(--text-secondary)", "whiteSpace": "pre-wrap"}), style=_card_style), spacing="2", width="100%"), rx.fragment()),
        spacing="4", width="100%",
    )


def _form_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(rx.el.button(rx.hstack(rx.icon(tag="arrow-left", size=14), _t("Back", "חזרה"), spacing="2", align="center"), on_click=MCPState.go_back, style=_btn_ghost), rx.spacer(), rx.heading(_t("Edit MCP Server", "עריכת שרת MCP"), size="5", weight="bold", style={"color": "var(--text-primary)"}), rx.spacer(), width="100%", align="center"),
        rx.box(rx.vstack(
            rx.vstack(rx.text(_t("Name", "שם"), style=_label_style), rx.el.input(value=MCPState.form_name, on_change=MCPState.set_form_name, style=_input_style), spacing="1", width="100%"),
            rx.vstack(rx.text(_t("Description", "תיאור"), style=_label_style), rx.el.input(value=MCPState.form_description, on_change=MCPState.set_form_description, style=_input_style), spacing="1", width="100%"),
            rx.vstack(rx.text(_t("Command", "פקודה"), style=_label_style), rx.el.input(value=MCPState.form_command, on_change=MCPState.set_form_command, style={**_input_style, "fontFamily": "var(--font-mono)"}, placeholder="python"), spacing="1", width="100%"),
            rx.vstack(rx.text(_t("Args (JSON)", "פרמטרים (JSON)"), style=_label_style), rx.el.input(value=MCPState.form_args, on_change=MCPState.set_form_args, style={**_input_style, "fontFamily": "var(--font-mono)"}, placeholder='["-m", "server"]'), spacing="1", width="100%"),
            rx.hstack(rx.el.button(_t("Cancel", "ביטול"), on_click=MCPState.go_back, style=_btn_secondary), rx.el.button(rx.hstack(rx.icon(tag="save", size=14), _t("Save", "שמירה"), spacing="2", align="center"), on_click=MCPState.save_server, style=_btn_primary), spacing="3", justify="end", width="100%"),
            spacing="4", width="100%",
        ), style={**_card_style, "padding": "24px", "maxWidth": "700px"}),
        spacing="4", width="100%",
    )


def mcp_servers_page() -> rx.Component:
    return rx.box(rx.cond(MCPState.view == "list", _list_view(), rx.cond(MCPState.view == "detail", _detail_view(), _form_view())), on_mount=MCPState.load_servers, width="100%")
