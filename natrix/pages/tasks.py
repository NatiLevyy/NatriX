"""Tasks/Kanban page -- board list and board view with columns and cards."""

import reflex as rx

from natrix.state.app_state import AppState
from natrix.state.tasks_state import TasksState

def _t(en: str, he: str) -> rx.Component:
    return rx.cond(AppState.language == "he", he, en)

_card_style = {"backgroundColor": "var(--bg-secondary)", "border": "1px solid var(--border-subtle)", "borderRadius": "8px", "padding": "16px"}
_btn_primary = {"backgroundColor": "var(--accent)", "color": "white", "borderRadius": "6px", "padding": "8px 16px", "fontSize": "13px", "fontWeight": "500", "cursor": "pointer", "border": "none", "_hover": {"opacity": "0.9"}}
_btn_secondary = {"backgroundColor": "transparent", "color": "var(--text-primary)", "borderRadius": "6px", "padding": "8px 16px", "fontSize": "13px", "fontWeight": "500", "cursor": "pointer", "border": "1px solid var(--border-subtle)", "_hover": {"backgroundColor": "var(--bg-tertiary)"}}
_btn_ghost = {"backgroundColor": "transparent", "color": "var(--text-secondary)", "borderRadius": "6px", "padding": "6px 12px", "fontSize": "13px", "cursor": "pointer", "border": "none", "_hover": {"backgroundColor": "var(--bg-tertiary)", "color": "var(--text-primary)"}}
_input_style = {"backgroundColor": "var(--bg-primary)", "border": "1px solid var(--border-subtle)", "borderRadius": "6px", "padding": "8px 12px", "fontSize": "14px", "color": "var(--text-primary)", "width": "100%", "_focus": {"borderColor": "var(--accent)", "outline": "none"}}
_label_style = {"fontSize": "12px", "fontWeight": "500", "color": "var(--text-secondary)", "marginBottom": "4px"}


def _priority_dot(priority: rx.Var) -> rx.Component:
    return rx.box(style={"width": "6px", "height": "6px", "borderRadius": "50%", "backgroundColor": rx.match(priority, ("urgent", "var(--error)"), ("high", "var(--warning)"), ("medium", "var(--accent)"), ("low", "var(--text-muted)"), "var(--text-muted)")})


def _task_card(card: dict) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(_priority_dot(card["priority"]), rx.text(card["title"], style={"fontWeight": "500", "color": "var(--text-primary)", "fontSize": "13px"}), spacing="2", align="center"),
            rx.cond(card["description"] != "", rx.text(card["description"], style={"color": "var(--text-muted)", "fontSize": "11px", "overflow": "hidden", "textOverflow": "ellipsis", "whiteSpace": "nowrap"}), rx.fragment()),
            rx.cond(card["assignee"] != "", rx.text(card["assignee"], style={"fontSize": "10px", "color": "var(--text-muted)"}), rx.fragment()),
            spacing="1",
        ),
        style={"backgroundColor": "var(--bg-primary)", "border": "1px solid var(--border-subtle)", "borderRadius": "6px", "padding": "10px", "cursor": "pointer", "_hover": {"borderColor": "var(--accent-subtle-border)"}},
    )


def _kanban_column(col: dict) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(col["name"], style={"fontWeight": "500", "fontSize": "13px", "color": "var(--text-secondary)"}),
                rx.spacer(),
                rx.el.button(rx.icon(tag="plus", size=12), on_click=TasksState.open_card_form(col["id"]), style={"backgroundColor": "transparent", "border": "none", "cursor": "pointer", "color": "var(--text-muted)", "padding": "2px", "_hover": {"color": "var(--text-primary)"}}),
                width="100%", align="center",
            ),
            rx.foreach(col["cards"].to(list[dict[str, str]]), _task_card),
            spacing="2",
            width="100%",
        ),
        style={"backgroundColor": "var(--bg-tertiary)", "borderRadius": "8px", "padding": "12px", "minWidth": "240px", "maxWidth": "280px", "minHeight": "300px", "flex": "1"},
    )


def _board_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.el.button(rx.hstack(rx.icon(tag="arrow-left", size=14), _t("Back", "חזרה"), spacing="2", align="center"), on_click=TasksState.go_back, style=_btn_ghost),
            rx.heading(TasksState.current_board["name"], size="6", weight="bold", style={"color": "var(--text-primary)"}),
            rx.spacer(),
            width="100%", align="center",
        ),
        rx.hstack(
            rx.foreach(TasksState.columns, _kanban_column),
            spacing="3",
            style={"overflowX": "auto", "padding": "4px 0", "width": "100%"},
        ),
        spacing="4", width="100%",
    )


def _board_item(board: dict) -> rx.Component:
    return rx.box(
        rx.hstack(rx.icon(tag="kanban", size=18, style={"color": "var(--accent)"}), rx.vstack(rx.text(board["name"], style={"fontWeight": "500", "color": "var(--text-primary)", "fontSize": "14px"}), rx.text(board["created_at"], style={"fontSize": "11px", "color": "var(--text-muted)"}), spacing="0"), spacing="3", align="center"),
        on_click=TasksState.view_board(board["id"]),
        style={**_card_style, "cursor": "pointer", "_hover": {"borderColor": "var(--accent-subtle-border)"}},
    )


def _empty_state() -> rx.Component:
    return rx.center(rx.vstack(rx.image(src=rx.cond(AppState.is_dark, "/logos/icon-transparent.svg", "/logos/icon-transparent-dark.svg"), width="48px", height="48px", style={"opacity": "0.25"}), rx.text(_t("No boards yet. Create your first board.", "עדיין אין לוחות. צור את הלוח הראשון שלך."), style={"color": "var(--text-muted)", "fontSize": "14px"}), rx.el.button(rx.hstack(rx.icon(tag="plus", size=14), _t("New Board", "לוח חדש"), spacing="2", align="center"), on_click=TasksState.open_board_form, style=_btn_primary), spacing="3", align="center", style={"padding": "60px 0"}), style={"width": "100%"})


def _list_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(rx.heading(_t("Tasks", "משימות"), size="6", weight="bold", style={"color": "var(--text-primary)"}), rx.spacer(), rx.el.button(rx.hstack(rx.icon(tag="plus", size=14), _t("New Board", "לוח חדש"), spacing="2", align="center"), on_click=TasksState.open_board_form, style=_btn_primary), width="100%", align="center"),
        rx.cond(TasksState.total_boards > 0, rx.box(rx.foreach(TasksState.boards, _board_item), style={"display": "grid", "gridTemplateColumns": "repeat(auto-fill, minmax(280px, 1fr))", "gap": "12px", "width": "100%"}), _empty_state()),
        spacing="4", width="100%",
    )


def _board_form_dialog() -> rx.Component:
    return rx.cond(TasksState.show_board_form, rx.box(rx.box(rx.vstack(
        rx.heading(_t("New Board", "לוח חדש"), size="4", weight="bold", style={"color": "var(--text-primary)"}),
        rx.vstack(rx.text(_t("Board Name", "שם הלוח"), style=_label_style), rx.el.input(value=TasksState.board_form_name, on_change=TasksState.set_board_form_name, placeholder=rx.cond(AppState.language == "he", "שם הלוח", "Board name"), style=_input_style), spacing="1", width="100%"),
        rx.text(_t("Default columns: Backlog, Todo, In Progress, Done", "עמודות ברירת מחדל: Backlog, Todo, In Progress, Done"), style={"fontSize": "12px", "color": "var(--text-muted)"}),
        rx.hstack(rx.el.button(_t("Cancel", "ביטול"), on_click=TasksState.close_board_form, style=_btn_secondary), rx.el.button(_t("Create", "יצירה"), on_click=TasksState.create_board, style=_btn_primary), spacing="3", justify="end", width="100%"),
        spacing="4",
    ), style={"backgroundColor": "var(--bg-secondary)", "border": "1px solid var(--border-subtle)", "borderRadius": "12px", "padding": "24px", "maxWidth": "400px", "width": "90%", "boxShadow": "var(--shadow-xl)"}), style={"position": "fixed", "top": "0", "left": "0", "right": "0", "bottom": "0", "display": "flex", "alignItems": "center", "justifyContent": "center", "backgroundColor": "rgba(0, 0, 0, 0.5)", "zIndex": "1000"}, on_click=TasksState.close_board_form), rx.fragment())


def _card_form_dialog() -> rx.Component:
    return rx.cond(TasksState.show_card_form, rx.box(rx.box(rx.vstack(
        rx.heading(_t("New Card", "כרטיס חדש"), size="4", weight="bold", style={"color": "var(--text-primary)"}),
        rx.vstack(rx.text(_t("Title", "כותרת"), style=_label_style), rx.el.input(value=TasksState.card_form_title, on_change=TasksState.set_card_form_title, style=_input_style), spacing="1", width="100%"),
        rx.vstack(rx.text(_t("Description", "תיאור"), style=_label_style), rx.el.input(value=TasksState.card_form_description, on_change=TasksState.set_card_form_description, style=_input_style), spacing="1", width="100%"),
        rx.hstack(
            rx.vstack(rx.text(_t("Priority", "עדיפות"), style=_label_style), rx.el.select(rx.el.option("Low", value="low"), rx.el.option("Medium", value="medium"), rx.el.option("High", value="high"), rx.el.option("Urgent", value="urgent"), value=TasksState.card_form_priority, on_change=TasksState.set_card_form_priority, style={**_input_style, "cursor": "pointer"}), spacing="1", flex="1"),
            rx.vstack(rx.text(_t("Assignee", "שיוך"), style=_label_style), rx.el.input(value=TasksState.card_form_assignee, on_change=TasksState.set_card_form_assignee, placeholder="human / agent", style=_input_style), spacing="1", flex="1"),
            spacing="3", width="100%",
        ),
        rx.hstack(rx.el.button(_t("Cancel", "ביטול"), on_click=TasksState.close_card_form, style=_btn_secondary), rx.el.button(_t("Create", "יצירה"), on_click=TasksState.create_card, style=_btn_primary), spacing="3", justify="end", width="100%"),
        spacing="4",
    ), style={"backgroundColor": "var(--bg-secondary)", "border": "1px solid var(--border-subtle)", "borderRadius": "12px", "padding": "24px", "maxWidth": "450px", "width": "90%", "boxShadow": "var(--shadow-xl)"}), style={"position": "fixed", "top": "0", "left": "0", "right": "0", "bottom": "0", "display": "flex", "alignItems": "center", "justifyContent": "center", "backgroundColor": "rgba(0, 0, 0, 0.5)", "zIndex": "1000"}, on_click=TasksState.close_card_form), rx.fragment())


def tasks_page() -> rx.Component:
    return rx.box(rx.cond(TasksState.view == "list", _list_view(), _board_view()), _board_form_dialog(), _card_form_dialog(), on_mount=TasksState.load_boards, width="100%")
