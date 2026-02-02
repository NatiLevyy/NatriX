"""Projects page -- card grid list, detail, and create/edit views."""

import reflex as rx

from natrix.state.app_state import AppState
from natrix.state.projects_state import ProjectsState


def _t(en: str, he: str) -> rx.Component:
    return rx.cond(AppState.language == "he", he, en)


_card_style = {"backgroundColor": "var(--bg-secondary)", "border": "1px solid var(--border-subtle)", "borderRadius": "8px", "padding": "16px"}
_btn_primary = {"backgroundColor": "var(--accent)", "color": "white", "borderRadius": "6px", "padding": "8px 16px", "fontSize": "13px", "fontWeight": "500", "cursor": "pointer", "border": "none", "_hover": {"opacity": "0.9"}}
_btn_secondary = {"backgroundColor": "transparent", "color": "var(--text-primary)", "borderRadius": "6px", "padding": "8px 16px", "fontSize": "13px", "fontWeight": "500", "cursor": "pointer", "border": "1px solid var(--border-subtle)", "_hover": {"backgroundColor": "var(--bg-tertiary)"}}
_btn_ghost = {"backgroundColor": "transparent", "color": "var(--text-secondary)", "borderRadius": "6px", "padding": "6px 12px", "fontSize": "13px", "cursor": "pointer", "border": "none", "_hover": {"backgroundColor": "var(--bg-tertiary)", "color": "var(--text-primary)"}}
_btn_danger = {"backgroundColor": "var(--error)", "color": "white", "borderRadius": "6px", "padding": "8px 16px", "fontSize": "13px", "fontWeight": "500", "cursor": "pointer", "border": "none"}
_input_style = {"backgroundColor": "var(--bg-primary)", "border": "1px solid var(--border-subtle)", "borderRadius": "6px", "padding": "8px 12px", "fontSize": "14px", "color": "var(--text-primary)", "width": "100%", "_focus": {"borderColor": "var(--accent)", "outline": "none"}}
_textarea_style = {**_input_style, "minHeight": "120px", "resize": "vertical"}
_label_style = {"fontSize": "12px", "fontWeight": "500", "color": "var(--text-secondary)", "marginBottom": "4px"}
_badge_style = {"padding": "2px 8px", "borderRadius": "4px", "fontSize": "11px", "fontWeight": "500"}


def _status_badge(status: rx.Var) -> rx.Component:
    """Status badge with semantic colors."""
    return rx.el.span(
        status,
        style={
            **_badge_style,
            "backgroundColor": rx.match(
                status,
                ("active", "var(--success-subtle)"),
                ("paused", "var(--warning-subtle)"),
                ("completed", "var(--accent-subtle)"),
                ("archived", "var(--bg-tertiary)"),
                "var(--bg-tertiary)",
            ),
            "color": rx.match(
                status,
                ("active", "var(--success)"),
                ("paused", "var(--warning)"),
                ("completed", "var(--accent)"),
                ("archived", "var(--text-muted)"),
                "var(--text-secondary)",
            ),
        },
    )


def _project_card(project: dict) -> rx.Component:
    """A project card in the grid."""
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(project["name"], style={"fontWeight": "500", "color": "var(--text-primary)", "fontSize": "14px"}),
                rx.spacer(),
                _status_badge(project["status"]),
                width="100%",
                align="center",
            ),
            rx.cond(
                project["description"] != "",
                rx.text(project["description"], style={"color": "var(--text-muted)", "fontSize": "12px", "overflow": "hidden", "textOverflow": "ellipsis", "display": "-webkit-box", "WebkitLineClamp": "2", "WebkitBoxOrient": "vertical"}),
                rx.fragment(),
            ),
            rx.cond(
                project["tech_stack"] != "",
                rx.hstack(
                    rx.foreach(
                        project["tech_stack"].to(str).split(","),
                        lambda tag: rx.el.span(tag, style={**_badge_style, "backgroundColor": "var(--bg-tertiary)", "color": "var(--text-secondary)"}),
                    ),
                    spacing="1",
                    style={"flexWrap": "wrap"},
                ),
                rx.fragment(),
            ),
            rx.text(project["updated_at"], style={"color": "var(--text-muted)", "fontSize": "11px"}),
            spacing="2",
        ),
        on_click=ProjectsState.view_project(project["id"]),
        style={
            **_card_style,
            "cursor": "pointer",
            "transition": "border-color 150ms ease, box-shadow 150ms ease",
            "_hover": {"borderColor": "var(--accent-subtle-border)", "boxShadow": "var(--shadow-md)"},
        },
    )


def _empty_state() -> rx.Component:
    return rx.center(
        rx.vstack(
            rx.image(src=rx.cond(AppState.is_dark, "/logos/icon-transparent.svg", "/logos/icon-transparent-dark.svg"), width="48px", height="48px", style={"opacity": "0.25"}),
            rx.text(_t("No projects yet. Create your first project.", "עדיין אין פרויקטים. צור את הפרויקט הראשון שלך."), style={"color": "var(--text-muted)", "fontSize": "14px"}),
            rx.el.button(rx.hstack(rx.icon(tag="plus", size=14), _t("New Project", "פרויקט חדש"), spacing="2", align="center"), on_click=ProjectsState.open_create_form, style=_btn_primary),
            spacing="3", align="center", style={"padding": "60px 0"},
        ),
        style={"width": "100%"},
    )


def _list_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.vstack(
                rx.heading(_t("Projects", "פרויקטים"), size="6", weight="bold", style={"color": "var(--text-primary)"}),
                rx.text(
                    rx.cond(ProjectsState.total_count > 0, ProjectsState.total_count.to(str) + rx.cond(AppState.language == "he", " פרויקטים", " projects"), _t("No projects", "אין פרויקטים")),
                    style={"color": "var(--text-muted)", "fontSize": "13px"},
                ),
                spacing="1",
            ),
            rx.spacer(),
            rx.el.button(rx.hstack(rx.icon(tag="plus", size=14), _t("New Project", "פרויקט חדש"), spacing="2", align="center"), on_click=ProjectsState.open_create_form, style=_btn_primary),
            width="100%", align="center",
        ),
        rx.hstack(
            rx.el.input(placeholder=rx.cond(AppState.language == "he", "...חיפוש פרויקטים", "Search projects..."), value=ProjectsState.search_query, on_change=ProjectsState.set_search, style={**_input_style, "maxWidth": "300px"}),
            rx.el.select(
                rx.el.option(_t("All Statuses", "כל הסטטוסים"), value="all"),
                rx.el.option("Active", value="active"),
                rx.el.option("Paused", value="paused"),
                rx.el.option("Completed", value="completed"),
                rx.el.option("Archived", value="archived"),
                value=rx.cond(ProjectsState.filter_status == "", "all", ProjectsState.filter_status),
                on_change=ProjectsState.set_filter,
                style={**_input_style, "maxWidth": "180px", "cursor": "pointer"},
            ),
            spacing="3", width="100%",
        ),
        rx.cond(
            ProjectsState.total_count > 0,
            rx.box(
                rx.foreach(ProjectsState.projects, _project_card),
                style={"display": "grid", "gridTemplateColumns": "repeat(auto-fill, minmax(280px, 1fr))", "gap": "12px", "width": "100%"},
            ),
            _empty_state(),
        ),
        spacing="4", width="100%",
    )


def _detail_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.el.button(rx.hstack(rx.icon(tag="arrow-left", size=14), _t("Back", "חזרה"), spacing="2", align="center"), on_click=ProjectsState.go_back, style=_btn_ghost),
            rx.spacer(),
            rx.hstack(
                rx.el.button(rx.hstack(rx.icon(tag="pencil", size=14), _t("Edit", "עריכה"), spacing="2", align="center"), on_click=ProjectsState.open_edit_form, style=_btn_secondary),
                rx.el.button(rx.hstack(rx.icon(tag="trash-2", size=14), _t("Delete", "מחיקה"), spacing="2", align="center"), on_click=ProjectsState.confirm_delete(ProjectsState.current_project["id"], ProjectsState.current_project["name"]), style={**_btn_ghost, "color": "var(--error)"}),
                spacing="2",
            ),
            width="100%", align="center",
        ),
        rx.heading(ProjectsState.current_project["name"], size="7", weight="bold", style={"color": "var(--text-primary)"}),
        rx.hstack(
            _status_badge(ProjectsState.current_project["status"]),
            rx.cond(ProjectsState.current_project["tech_stack"] != "", rx.text(ProjectsState.current_project["tech_stack"], style={"fontSize": "12px", "color": "var(--text-secondary)"}), rx.fragment()),
            rx.text(ProjectsState.current_project["updated_at"], style={"fontSize": "12px", "color": "var(--text-muted)"}),
            spacing="3", align="center", style={"flexWrap": "wrap"},
        ),
        rx.cond(ProjectsState.current_project["description"] != "", rx.text(ProjectsState.current_project["description"], style={"color": "var(--text-secondary)", "fontSize": "14px"}), rx.fragment()),
        rx.cond(ProjectsState.current_project["directory_path"] != "", rx.hstack(rx.icon(tag="folder", size=12, style={"color": "var(--text-muted)"}), rx.text(ProjectsState.current_project["directory_path"], style={"fontSize": "12px", "color": "var(--text-muted)", "fontFamily": "var(--font-mono)"}), spacing="1", align="center"), rx.fragment()),
        rx.cond(
            ProjectsState.current_project["notes"] != "",
            rx.box(rx.markdown(ProjectsState.current_project["notes"]), style={**_card_style, "padding": "20px", "lineHeight": "1.6", "fontSize": "14px"}),
            rx.fragment(),
        ),
        spacing="4", width="100%",
    )


def _form_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.el.button(rx.hstack(rx.icon(tag="arrow-left", size=14), _t("Back", "חזרה"), spacing="2", align="center"), on_click=ProjectsState.go_back, style=_btn_ghost),
            rx.spacer(),
            rx.heading(rx.cond(ProjectsState.editing_id != "", _t("Edit Project", "עריכת פרויקט"), _t("New Project", "פרויקט חדש")), size="5", weight="bold", style={"color": "var(--text-primary)"}),
            rx.spacer(),
            width="100%", align="center",
        ),
        rx.box(
            rx.vstack(
                rx.vstack(rx.text(_t("Name", "שם"), style=_label_style), rx.el.input(value=ProjectsState.form_name, on_change=ProjectsState.set_form_name, placeholder=rx.cond(AppState.language == "he", "שם הפרויקט", "Project name"), style=_input_style), spacing="1", width="100%"),
                rx.vstack(rx.text(_t("Description", "תיאור"), style=_label_style), rx.el.input(value=ProjectsState.form_description, on_change=ProjectsState.set_form_description, style=_input_style), spacing="1", width="100%"),
                rx.hstack(
                    rx.vstack(rx.text(_t("Status", "סטטוס"), style=_label_style), rx.el.select(rx.el.option("Active", value="active"), rx.el.option("Paused", value="paused"), rx.el.option("Completed", value="completed"), rx.el.option("Archived", value="archived"), value=ProjectsState.form_status, on_change=ProjectsState.set_form_status, style={**_input_style, "cursor": "pointer"}), spacing="1", flex="1"),
                    rx.vstack(rx.text(_t("Tech Stack", "טכנולוגיות"), style=_label_style), rx.el.input(value=ProjectsState.form_tech_stack, on_change=ProjectsState.set_form_tech_stack, placeholder="python, react, sqlite", style=_input_style), spacing="1", flex="1"),
                    spacing="3", width="100%",
                ),
                rx.vstack(rx.text(_t("Directory", "תיקייה"), style=_label_style), rx.el.input(value=ProjectsState.form_directory_path, on_change=ProjectsState.set_form_directory_path, style={**_input_style, "fontFamily": "var(--font-mono)"}, placeholder="/path/to/project"), spacing="1", width="100%"),
                rx.vstack(rx.text(_t("Notes", "הערות"), style=_label_style), rx.el.textarea(value=ProjectsState.form_notes, on_change=ProjectsState.set_form_notes, placeholder=rx.cond(AppState.language == "he", "...הערות (מרקדאון)", "Notes (markdown)..."), style={**_textarea_style, "minHeight": "200px"}), spacing="1", width="100%"),
                rx.hstack(rx.el.button(_t("Cancel", "ביטול"), on_click=ProjectsState.go_back, style=_btn_secondary), rx.el.button(rx.hstack(rx.icon(tag="save", size=14), _t("Save", "שמירה"), spacing="2", align="center"), on_click=ProjectsState.save_project, style=_btn_primary), spacing="3", justify="end", width="100%"),
                spacing="4", width="100%",
            ),
            style={**_card_style, "padding": "24px", "maxWidth": "700px"},
        ),
        spacing="4", width="100%",
    )


def _delete_dialog() -> rx.Component:
    return rx.cond(
        ProjectsState.show_delete_dialog,
        rx.box(
            rx.box(
                rx.vstack(
                    rx.hstack(rx.icon(tag="triangle-alert", size=20, style={"color": "var(--error)"}), rx.heading(_t("Delete Project", "מחיקת פרויקט"), size="4", weight="bold", style={"color": "var(--text-primary)"}), spacing="2", align="center"),
                    rx.text(rx.cond(AppState.language == "he", "האם אתה בטוח שברצונך למחוק את \"" + ProjectsState.delete_target_name + "\"?", "Are you sure you want to delete \"" + ProjectsState.delete_target_name + "\"?"), style={"color": "var(--text-secondary)", "fontSize": "14px"}),
                    rx.hstack(rx.el.button(_t("Cancel", "ביטול"), on_click=ProjectsState.cancel_delete, style=_btn_secondary), rx.el.button(_t("Delete", "מחיקה"), on_click=ProjectsState.execute_delete, style=_btn_danger), spacing="3", justify="end", width="100%"),
                    spacing="4",
                ),
                style={"backgroundColor": "var(--bg-secondary)", "border": "1px solid var(--border-subtle)", "borderRadius": "12px", "padding": "24px", "maxWidth": "400px", "width": "90%", "boxShadow": "var(--shadow-xl)"},
            ),
            style={"position": "fixed", "top": "0", "left": "0", "right": "0", "bottom": "0", "display": "flex", "alignItems": "center", "justifyContent": "center", "backgroundColor": "rgba(0, 0, 0, 0.5)", "zIndex": "1000"},
            on_click=ProjectsState.cancel_delete,
        ),
        rx.fragment(),
    )


def projects_page() -> rx.Component:
    return rx.box(
        rx.cond(ProjectsState.view == "list", _list_view(), rx.cond(ProjectsState.view == "detail", _detail_view(), _form_view())),
        _delete_dialog(),
        on_mount=ProjectsState.load_projects,
        width="100%",
    )
