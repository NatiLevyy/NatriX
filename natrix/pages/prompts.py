"""Prompts page -- list, detail with version history, and create/edit."""

import reflex as rx

from natrix.state.app_state import AppState
from natrix.state.prompts_state import PromptsState

def _t(en: str, he: str) -> rx.Component:
    return rx.cond(AppState.language == "he", he, en)

_card_style = {"backgroundColor": "var(--bg-secondary)", "border": "1px solid var(--border-subtle)", "borderRadius": "8px", "padding": "16px"}
_btn_primary = {"backgroundColor": "var(--accent)", "color": "white", "borderRadius": "6px", "padding": "8px 16px", "fontSize": "13px", "fontWeight": "500", "cursor": "pointer", "border": "none", "_hover": {"opacity": "0.9"}}
_btn_secondary = {"backgroundColor": "transparent", "color": "var(--text-primary)", "borderRadius": "6px", "padding": "8px 16px", "fontSize": "13px", "fontWeight": "500", "cursor": "pointer", "border": "1px solid var(--border-subtle)", "_hover": {"backgroundColor": "var(--bg-tertiary)"}}
_btn_ghost = {"backgroundColor": "transparent", "color": "var(--text-secondary)", "borderRadius": "6px", "padding": "6px 12px", "fontSize": "13px", "cursor": "pointer", "border": "none", "_hover": {"backgroundColor": "var(--bg-tertiary)", "color": "var(--text-primary)"}}
_btn_danger = {"backgroundColor": "var(--error)", "color": "white", "borderRadius": "6px", "padding": "8px 16px", "fontSize": "13px", "fontWeight": "500", "cursor": "pointer", "border": "none"}
_input_style = {"backgroundColor": "var(--bg-primary)", "border": "1px solid var(--border-subtle)", "borderRadius": "6px", "padding": "8px 12px", "fontSize": "14px", "color": "var(--text-primary)", "width": "100%", "_focus": {"borderColor": "var(--accent)", "outline": "none"}}
_textarea_style = {**_input_style, "minHeight": "120px", "resize": "vertical", "fontFamily": "var(--font-mono)"}
_label_style = {"fontSize": "12px", "fontWeight": "500", "color": "var(--text-secondary)", "marginBottom": "4px"}
_badge_style = {"padding": "2px 8px", "borderRadius": "4px", "fontSize": "11px", "fontWeight": "500", "backgroundColor": "var(--bg-tertiary)", "color": "var(--text-secondary)"}


def _category_badge(cat: rx.Var) -> rx.Component:
    return rx.el.span(cat, style={**_badge_style, "backgroundColor": rx.match(cat, ("system_prompt", "var(--error-subtle)"), ("meta_prompt", "var(--warning-subtle)"), ("template", "var(--accent-subtle)"), ("snippet", "var(--bg-tertiary)"), "var(--bg-tertiary)"), "color": rx.match(cat, ("system_prompt", "var(--error)"), ("meta_prompt", "var(--warning)"), ("template", "var(--accent)"), ("snippet", "var(--text-muted)"), "var(--text-secondary)")})


def _prompt_row(prompt: dict) -> rx.Component:
    return rx.el.tr(
        rx.el.td(rx.text(prompt["name"], style={"fontWeight": "500", "color": "var(--text-primary)", "fontSize": "14px"}), style={"padding": "10px 12px"}),
        rx.el.td(_category_badge(prompt["category"]), style={"padding": "10px 12px"}),
        rx.el.td(rx.text("v" + prompt["version"].to(str), style={"color": "var(--text-secondary)", "fontSize": "12px", "fontFamily": "var(--font-mono)"}), style={"padding": "10px 12px"}),
        rx.el.td(rx.text(prompt["updated_at"], style={"color": "var(--text-muted)", "fontSize": "12px"}), style={"padding": "10px 12px"}),
        on_click=PromptsState.view_prompt(prompt["id"]),
        style={"cursor": "pointer", "borderBottom": "1px solid var(--border-subtle)", "_hover": {"backgroundColor": "var(--bg-tertiary)"}},
    )


def _empty_state() -> rx.Component:
    return rx.center(rx.vstack(rx.image(src=rx.cond(AppState.is_dark, "/logos/icon-transparent.svg", "/logos/icon-transparent-dark.svg"), width="48px", height="48px", style={"opacity": "0.25"}), rx.text(_t("No prompts yet. Create your first prompt.", "עדיין אין פרומפטים. צור את הפרומפט הראשון שלך."), style={"color": "var(--text-muted)", "fontSize": "14px"}), rx.el.button(rx.hstack(rx.icon(tag="plus", size=14), _t("New Prompt", "פרומפט חדש"), spacing="2", align="center"), on_click=PromptsState.open_create_form, style=_btn_primary), spacing="3", align="center", style={"padding": "60px 0"}), style={"width": "100%"})


def _list_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.vstack(rx.heading(_t("Prompts", "פרומפטים"), size="6", weight="bold", style={"color": "var(--text-primary)"}), rx.text(rx.cond(PromptsState.total_count > 0, PromptsState.total_count.to(str) + rx.cond(AppState.language == "he", " פרומפטים", " prompts"), _t("No prompts", "אין פרומפטים")), style={"color": "var(--text-muted)", "fontSize": "13px"}), spacing="1"),
            rx.spacer(),
            rx.el.button(rx.hstack(rx.icon(tag="plus", size=14), _t("New Prompt", "פרומפט חדש"), spacing="2", align="center"), on_click=PromptsState.open_create_form, style=_btn_primary),
            width="100%", align="center",
        ),
        rx.hstack(
            rx.el.input(placeholder=rx.cond(AppState.language == "he", "...חיפוש פרומפטים", "Search prompts..."), value=PromptsState.search_query, on_change=PromptsState.set_search, style={**_input_style, "maxWidth": "300px"}),
            rx.el.select(rx.el.option(_t("All Categories", "כל הקטגוריות"), value="all"), rx.el.option("System Prompt", value="system_prompt"), rx.el.option("Meta Prompt", value="meta_prompt"), rx.el.option("Template", value="template"), rx.el.option("Snippet", value="snippet"), value=rx.cond(PromptsState.filter_category == "", "all", PromptsState.filter_category), on_change=PromptsState.set_filter, style={**_input_style, "maxWidth": "180px", "cursor": "pointer"}),
            spacing="3", width="100%",
        ),
        rx.cond(
            PromptsState.total_count > 0,
            rx.box(rx.el.table(
                rx.el.thead(rx.el.tr(
                    rx.el.th(_t("Name", "שם"), style={"padding": "8px 12px", "fontSize": "12px", "fontWeight": "500", "color": "var(--text-secondary)", "textAlign": "start"}),
                    rx.el.th(_t("Category", "קטגוריה"), style={"padding": "8px 12px", "fontSize": "12px", "fontWeight": "500", "color": "var(--text-secondary)", "textAlign": "start"}),
                    rx.el.th(_t("Version", "גרסה"), style={"padding": "8px 12px", "fontSize": "12px", "fontWeight": "500", "color": "var(--text-secondary)", "textAlign": "start"}),
                    rx.el.th(_t("Updated", "עודכן"), style={"padding": "8px 12px", "fontSize": "12px", "fontWeight": "500", "color": "var(--text-secondary)", "textAlign": "start"}),
                    style={"borderBottom": "1px solid var(--border-subtle)", "backgroundColor": "var(--bg-tertiary)"},
                )),
                rx.el.tbody(rx.foreach(PromptsState.prompts, _prompt_row)),
                style={"width": "100%", "borderCollapse": "collapse"},
            ), style={**_card_style, "padding": "0", "overflow": "hidden"}),
            _empty_state(),
        ),
        spacing="4", width="100%",
    )


def _version_item(ver: dict) -> rx.Component:
    return rx.hstack(
        rx.text("v" + ver["version"].to(str), style={"fontWeight": "500", "fontSize": "12px", "color": "var(--accent)", "fontFamily": "var(--font-mono)", "minWidth": "30px"}),
        rx.text(ver["created_at"], style={"fontSize": "11px", "color": "var(--text-muted)", "minWidth": "100px"}),
        rx.text(ver["content_preview"], style={"fontSize": "11px", "color": "var(--text-secondary)", "overflow": "hidden", "textOverflow": "ellipsis", "whiteSpace": "nowrap", "flex": "1"}),
        spacing="2", align="center", style={"padding": "6px 0", "borderBottom": "1px solid var(--border-subtle)"},
    )


def _detail_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.el.button(rx.hstack(rx.icon(tag="arrow-left", size=14), _t("Back", "חזרה"), spacing="2", align="center"), on_click=PromptsState.go_back, style=_btn_ghost),
            rx.spacer(),
            rx.hstack(
                rx.el.button(rx.hstack(rx.icon(tag="pencil", size=14), _t("Edit", "עריכה"), spacing="2", align="center"), on_click=PromptsState.open_edit_form, style=_btn_secondary),
                rx.el.button(rx.hstack(rx.icon(tag="trash-2", size=14), _t("Delete", "מחיקה"), spacing="2", align="center"), on_click=PromptsState.confirm_delete(PromptsState.current_prompt["id"], PromptsState.current_prompt["name"]), style={**_btn_ghost, "color": "var(--error)"}),
                spacing="2",
            ),
            width="100%", align="center",
        ),
        rx.heading(PromptsState.current_prompt["name"], size="7", weight="bold", style={"color": "var(--text-primary)"}),
        rx.hstack(_category_badge(PromptsState.current_prompt["category"]), rx.text("v" + PromptsState.current_prompt["version"].to(str), style={"fontSize": "12px", "color": "var(--text-secondary)", "fontFamily": "var(--font-mono)"}), rx.text(PromptsState.current_prompt["updated_at"], style={"fontSize": "12px", "color": "var(--text-muted)"}), spacing="3", align="center"),
        rx.cond(PromptsState.current_prompt["description"] != "", rx.text(PromptsState.current_prompt["description"], style={"color": "var(--text-secondary)", "fontSize": "14px"}), rx.fragment()),
        # Prompt content
        rx.box(
            rx.el.pre(rx.el.code(PromptsState.current_prompt["content"]), style={"whiteSpace": "pre-wrap", "wordBreak": "break-word", "fontSize": "13px", "fontFamily": "var(--font-mono)", "color": "var(--text-primary)", "lineHeight": "1.6"}),
            style={**_card_style, "padding": "20px", "overflow": "auto", "maxHeight": "500px"},
        ),
        # Version history
        rx.cond(
            PromptsState.versions.length() > 0,
            rx.vstack(
                rx.heading(_t("Version History", "היסטוריית גרסאות"), size="4", weight="medium", style={"color": "var(--text-primary)"}),
                rx.box(rx.foreach(PromptsState.versions, _version_item), style={**_card_style, "padding": "12px"}),
                spacing="2", width="100%",
            ),
            rx.fragment(),
        ),
        spacing="4", width="100%",
    )


def _form_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(rx.el.button(rx.hstack(rx.icon(tag="arrow-left", size=14), _t("Back", "חזרה"), spacing="2", align="center"), on_click=PromptsState.go_back, style=_btn_ghost), rx.spacer(), rx.heading(rx.cond(PromptsState.editing_id != "", _t("Edit Prompt", "עריכת פרומפט"), _t("New Prompt", "פרומפט חדש")), size="5", weight="bold", style={"color": "var(--text-primary)"}), rx.spacer(), width="100%", align="center"),
        rx.box(
            rx.vstack(
                rx.vstack(rx.text(_t("Name", "שם"), style=_label_style), rx.el.input(value=PromptsState.form_name, on_change=PromptsState.set_form_name, style=_input_style), spacing="1", width="100%"),
                rx.vstack(rx.text(_t("Description", "תיאור"), style=_label_style), rx.el.input(value=PromptsState.form_description, on_change=PromptsState.set_form_description, style=_input_style), spacing="1", width="100%"),
                rx.hstack(
                    rx.vstack(rx.text(_t("Category", "קטגוריה"), style=_label_style), rx.el.select(rx.el.option("System Prompt", value="system_prompt"), rx.el.option("Meta Prompt", value="meta_prompt"), rx.el.option("Template", value="template"), rx.el.option("Snippet", value="snippet"), value=PromptsState.form_category, on_change=PromptsState.set_form_category, style={**_input_style, "cursor": "pointer"}), spacing="1", flex="1"),
                    rx.vstack(rx.text(_t("Tags", "תגיות"), style=_label_style), rx.el.input(value=PromptsState.form_tags, on_change=PromptsState.set_form_tags, placeholder="tag1, tag2", style=_input_style), spacing="1", flex="1"),
                    spacing="3", width="100%",
                ),
                rx.vstack(rx.text(_t("Content", "תוכן"), style=_label_style), rx.el.textarea(value=PromptsState.form_content, on_change=PromptsState.set_form_content, placeholder=rx.cond(AppState.language == "he", "...תוכן הפרומפט", "Prompt content..."), style={**_textarea_style, "minHeight": "300px"}), spacing="1", width="100%"),
                rx.hstack(rx.el.button(_t("Cancel", "ביטול"), on_click=PromptsState.go_back, style=_btn_secondary), rx.el.button(rx.hstack(rx.icon(tag="save", size=14), _t("Save", "שמירה"), spacing="2", align="center"), on_click=PromptsState.save_prompt, style=_btn_primary), spacing="3", justify="end", width="100%"),
                spacing="4", width="100%",
            ),
            style={**_card_style, "padding": "24px", "maxWidth": "700px"},
        ),
        spacing="4", width="100%",
    )


def _delete_dialog() -> rx.Component:
    return rx.cond(PromptsState.show_delete_dialog, rx.box(rx.box(rx.vstack(rx.hstack(rx.icon(tag="triangle-alert", size=20, style={"color": "var(--error)"}), rx.heading(_t("Delete Prompt", "מחיקת פרומפט"), size="4", weight="bold", style={"color": "var(--text-primary)"}), spacing="2", align="center"), rx.text(rx.cond(AppState.language == "he", "האם אתה בטוח שברצונך למחוק את \"" + PromptsState.delete_target_name + "\"?", "Are you sure you want to delete \"" + PromptsState.delete_target_name + "\"?"), style={"color": "var(--text-secondary)", "fontSize": "14px"}), rx.hstack(rx.el.button(_t("Cancel", "ביטול"), on_click=PromptsState.cancel_delete, style=_btn_secondary), rx.el.button(_t("Delete", "מחיקה"), on_click=PromptsState.execute_delete, style=_btn_danger), spacing="3", justify="end", width="100%"), spacing="4"), style={"backgroundColor": "var(--bg-secondary)", "border": "1px solid var(--border-subtle)", "borderRadius": "12px", "padding": "24px", "maxWidth": "400px", "width": "90%", "boxShadow": "var(--shadow-xl)"}), style={"position": "fixed", "top": "0", "left": "0", "right": "0", "bottom": "0", "display": "flex", "alignItems": "center", "justifyContent": "center", "backgroundColor": "rgba(0, 0, 0, 0.5)", "zIndex": "1000"}, on_click=PromptsState.cancel_delete), rx.fragment())


def prompts_page() -> rx.Component:
    return rx.box(rx.cond(PromptsState.view == "list", _list_view(), rx.cond(PromptsState.view == "detail", _detail_view(), _form_view())), _delete_dialog(), on_mount=PromptsState.load_prompts, width="100%")
