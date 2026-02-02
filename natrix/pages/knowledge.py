"""Knowledge Base page -- card list, detail, and create/edit."""

import reflex as rx

from natrix.state.app_state import AppState
from natrix.state.knowledge_state import KnowledgeState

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
_badge_style = {"padding": "2px 8px", "borderRadius": "4px", "fontSize": "11px", "fontWeight": "500", "backgroundColor": "var(--bg-tertiary)", "color": "var(--text-secondary)"}


def _entry_card(entry: dict) -> rx.Component:
    return rx.box(
        rx.vstack(
            rx.hstack(
                rx.text(entry["title"], style={"fontWeight": "500", "color": "var(--text-primary)", "fontSize": "14px"}),
                rx.spacer(),
                rx.cond(entry["category"] != "", rx.el.span(entry["category"], style=_badge_style), rx.fragment()),
                width="100%", align="center",
            ),
            rx.cond(entry["content_preview"] != "", rx.text(entry["content_preview"], style={"color": "var(--text-muted)", "fontSize": "12px", "lineHeight": "1.5"}), rx.fragment()),
            rx.hstack(
                rx.cond(entry["tags"] != "", rx.hstack(rx.icon(tag="tag", size=10, style={"color": "var(--text-muted)"}), rx.text(entry["tags"], style={"fontSize": "11px", "color": "var(--text-muted)"}), spacing="1", align="center"), rx.fragment()),
                rx.spacer(),
                rx.text(entry["updated_at"], style={"fontSize": "11px", "color": "var(--text-muted)"}),
                width="100%", align="center",
            ),
            spacing="2",
        ),
        on_click=KnowledgeState.view_entry(entry["id"]),
        style={**_card_style, "cursor": "pointer", "transition": "border-color 150ms ease", "_hover": {"borderColor": "var(--accent-subtle-border)"}},
    )


def _empty_state() -> rx.Component:
    return rx.center(rx.vstack(rx.image(src=rx.cond(AppState.is_dark, "/logos/icon-transparent.svg", "/logos/icon-transparent-dark.svg"), width="48px", height="48px", style={"opacity": "0.25"}), rx.text(_t("No entries yet. Add your first knowledge entry.", "עדיין אין רשומות. הוסף את הרשומה הראשונה שלך."), style={"color": "var(--text-muted)", "fontSize": "14px"}), rx.el.button(rx.hstack(rx.icon(tag="plus", size=14), _t("New Entry", "רשומה חדשה"), spacing="2", align="center"), on_click=KnowledgeState.open_create_form, style=_btn_primary), spacing="3", align="center", style={"padding": "60px 0"}), style={"width": "100%"})


def _list_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(
            rx.vstack(rx.heading(_t("Knowledge Base", "מאגר ידע"), size="6", weight="bold", style={"color": "var(--text-primary)"}), rx.text(rx.cond(KnowledgeState.total_count > 0, KnowledgeState.total_count.to(str) + rx.cond(AppState.language == "he", " רשומות", " entries"), _t("No entries", "אין רשומות")), style={"color": "var(--text-muted)", "fontSize": "13px"}), spacing="1"),
            rx.spacer(),
            rx.el.button(rx.hstack(rx.icon(tag="plus", size=14), _t("New Entry", "רשומה חדשה"), spacing="2", align="center"), on_click=KnowledgeState.open_create_form, style=_btn_primary),
            width="100%", align="center",
        ),
        rx.hstack(
            rx.el.input(placeholder=rx.cond(AppState.language == "he", "...חיפוש במאגר הידע", "Search knowledge base..."), value=KnowledgeState.search_query, on_change=KnowledgeState.set_search, style={**_input_style, "maxWidth": "300px"}),
            rx.el.select(rx.el.option(_t("All Categories", "כל הקטגוריות"), value="all"), rx.el.option("Note", value="note"), rx.el.option("Reference", value="reference"), rx.el.option("Learning", value="learning"), rx.el.option("Snippet", value="snippet"), value=rx.cond(KnowledgeState.filter_category == "", "all", KnowledgeState.filter_category), on_change=KnowledgeState.set_filter, style={**_input_style, "maxWidth": "180px", "cursor": "pointer"}),
            spacing="3", width="100%",
        ),
        rx.cond(
            KnowledgeState.total_count > 0,
            rx.box(rx.foreach(KnowledgeState.entries, _entry_card), style={"display": "grid", "gridTemplateColumns": "repeat(auto-fill, minmax(320px, 1fr))", "gap": "12px", "width": "100%"}),
            _empty_state(),
        ),
        spacing="4", width="100%",
    )


def _detail_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(rx.el.button(rx.hstack(rx.icon(tag="arrow-left", size=14), _t("Back", "חזרה"), spacing="2", align="center"), on_click=KnowledgeState.go_back, style=_btn_ghost), rx.spacer(), rx.hstack(rx.el.button(rx.hstack(rx.icon(tag="pencil", size=14), _t("Edit", "עריכה"), spacing="2", align="center"), on_click=KnowledgeState.open_edit_form, style=_btn_secondary), rx.el.button(rx.hstack(rx.icon(tag="trash-2", size=14), _t("Delete", "מחיקה"), spacing="2", align="center"), on_click=KnowledgeState.confirm_delete(KnowledgeState.current_entry["id"], KnowledgeState.current_entry["title"]), style={**_btn_ghost, "color": "var(--error)"}), spacing="2"), width="100%", align="center"),
        rx.heading(KnowledgeState.current_entry["title"], size="7", weight="bold", style={"color": "var(--text-primary)"}),
        rx.hstack(rx.cond(KnowledgeState.current_entry["category"] != "", rx.el.span(KnowledgeState.current_entry["category"], style=_badge_style), rx.fragment()), rx.cond(KnowledgeState.current_entry["tags"] != "", rx.hstack(rx.icon(tag="tag", size=12, style={"color": "var(--text-muted)"}), rx.text(KnowledgeState.current_entry["tags"], style={"fontSize": "12px", "color": "var(--text-muted)"}), spacing="1", align="center"), rx.fragment()), rx.text(KnowledgeState.current_entry["updated_at"], style={"fontSize": "12px", "color": "var(--text-muted)"}), spacing="3", align="center", style={"flexWrap": "wrap"}),
        rx.cond(KnowledgeState.current_entry["source_url"] != "", rx.hstack(rx.icon(tag="link", size=12, style={"color": "var(--text-muted)"}), rx.text(KnowledgeState.current_entry["source_url"], style={"fontSize": "12px", "color": "var(--accent)", "fontFamily": "var(--font-mono)"}), spacing="1", align="center"), rx.fragment()),
        rx.cond(KnowledgeState.current_entry["content"] != "", rx.box(rx.markdown(KnowledgeState.current_entry["content"]), style={**_card_style, "padding": "20px", "lineHeight": "1.6", "fontSize": "14px"}), rx.center(rx.text(_t("No content", "אין תוכן"), style={"color": "var(--text-muted)", "padding": "40px 0"}))),
        spacing="4", width="100%",
    )


def _form_view() -> rx.Component:
    return rx.vstack(
        rx.hstack(rx.el.button(rx.hstack(rx.icon(tag="arrow-left", size=14), _t("Back", "חזרה"), spacing="2", align="center"), on_click=KnowledgeState.go_back, style=_btn_ghost), rx.spacer(), rx.heading(rx.cond(KnowledgeState.editing_id != "", _t("Edit Entry", "עריכת רשומה"), _t("New Entry", "רשומה חדשה")), size="5", weight="bold", style={"color": "var(--text-primary)"}), rx.spacer(), width="100%", align="center"),
        rx.box(rx.vstack(
            rx.vstack(rx.text(_t("Title", "כותרת"), style=_label_style), rx.el.input(value=KnowledgeState.form_title, on_change=KnowledgeState.set_form_title, style=_input_style), spacing="1", width="100%"),
            rx.hstack(
                rx.vstack(rx.text(_t("Category", "קטגוריה"), style=_label_style), rx.el.select(rx.el.option("Note", value="note"), rx.el.option("Reference", value="reference"), rx.el.option("Learning", value="learning"), rx.el.option("Snippet", value="snippet"), value=rx.cond(KnowledgeState.form_category == "", "note", KnowledgeState.form_category), on_change=KnowledgeState.set_form_category, style={**_input_style, "cursor": "pointer"}), spacing="1", flex="1"),
                rx.vstack(rx.text(_t("Tags", "תגיות"), style=_label_style), rx.el.input(value=KnowledgeState.form_tags, on_change=KnowledgeState.set_form_tags, placeholder="tag1, tag2", style=_input_style), spacing="1", flex="1"),
                spacing="3", width="100%",
            ),
            rx.vstack(rx.text(_t("Source URL", "כתובת מקור"), style=_label_style), rx.el.input(value=KnowledgeState.form_source_url, on_change=KnowledgeState.set_form_source_url, placeholder="https://...", style=_input_style), spacing="1", width="100%"),
            rx.vstack(rx.text(_t("Content", "תוכן"), style=_label_style), rx.el.textarea(value=KnowledgeState.form_content, on_change=KnowledgeState.set_form_content, placeholder=rx.cond(AppState.language == "he", "...תוכן (מרקדאון)", "Content (markdown)..."), style={**_textarea_style, "minHeight": "300px"}), spacing="1", width="100%"),
            rx.hstack(rx.el.button(_t("Cancel", "ביטול"), on_click=KnowledgeState.go_back, style=_btn_secondary), rx.el.button(rx.hstack(rx.icon(tag="save", size=14), _t("Save", "שמירה"), spacing="2", align="center"), on_click=KnowledgeState.save_entry, style=_btn_primary), spacing="3", justify="end", width="100%"),
            spacing="4", width="100%",
        ), style={**_card_style, "padding": "24px", "maxWidth": "700px"}),
        spacing="4", width="100%",
    )


def _delete_dialog() -> rx.Component:
    return rx.cond(KnowledgeState.show_delete_dialog, rx.box(rx.box(rx.vstack(rx.hstack(rx.icon(tag="triangle-alert", size=20, style={"color": "var(--error)"}), rx.heading(_t("Delete Entry", "מחיקת רשומה"), size="4", weight="bold", style={"color": "var(--text-primary)"}), spacing="2", align="center"), rx.text(rx.cond(AppState.language == "he", "האם אתה בטוח שברצונך למחוק את \"" + KnowledgeState.delete_target_name + "\"?", "Are you sure you want to delete \"" + KnowledgeState.delete_target_name + "\"?"), style={"color": "var(--text-secondary)", "fontSize": "14px"}), rx.hstack(rx.el.button(_t("Cancel", "ביטול"), on_click=KnowledgeState.cancel_delete, style=_btn_secondary), rx.el.button(_t("Delete", "מחיקה"), on_click=KnowledgeState.execute_delete, style=_btn_danger), spacing="3", justify="end", width="100%"), spacing="4"), style={"backgroundColor": "var(--bg-secondary)", "border": "1px solid var(--border-subtle)", "borderRadius": "12px", "padding": "24px", "maxWidth": "400px", "width": "90%", "boxShadow": "var(--shadow-xl)"}), style={"position": "fixed", "top": "0", "left": "0", "right": "0", "bottom": "0", "display": "flex", "alignItems": "center", "justifyContent": "center", "backgroundColor": "rgba(0, 0, 0, 0.5)", "zIndex": "1000"}, on_click=KnowledgeState.cancel_delete), rx.fragment())


def knowledge_page() -> rx.Component:
    return rx.box(rx.cond(KnowledgeState.view == "list", _list_view(), rx.cond(KnowledgeState.view == "detail", _detail_view(), _form_view())), _delete_dialog(), on_mount=KnowledgeState.load_entries, width="100%")
