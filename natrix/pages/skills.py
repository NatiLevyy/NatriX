"""Skills page -- list, detail, and create/edit views."""

import reflex as rx

from natrix.state.app_state import AppState
from natrix.state.skills_state import SkillsState


def _t(en: str, he: str) -> rx.Component:
    """Bilingual text helper."""
    return rx.cond(AppState.language == "he", he, en)


# -- Shared styles --

_card_style = {
    "backgroundColor": "var(--bg-secondary)",
    "border": "1px solid var(--border-subtle)",
    "borderRadius": "8px",
    "padding": "16px",
}

_btn_primary = {
    "backgroundColor": "var(--accent)",
    "color": "white",
    "borderRadius": "6px",
    "padding": "8px 16px",
    "fontSize": "13px",
    "fontWeight": "500",
    "cursor": "pointer",
    "border": "none",
    "transition": "opacity 150ms ease",
    "_hover": {"opacity": "0.9"},
}

_btn_secondary = {
    "backgroundColor": "transparent",
    "color": "var(--text-primary)",
    "borderRadius": "6px",
    "padding": "8px 16px",
    "fontSize": "13px",
    "fontWeight": "500",
    "cursor": "pointer",
    "border": "1px solid var(--border-subtle)",
    "transition": "background 150ms ease",
    "_hover": {"backgroundColor": "var(--bg-tertiary)"},
}

_btn_ghost = {
    "backgroundColor": "transparent",
    "color": "var(--text-secondary)",
    "borderRadius": "6px",
    "padding": "6px 12px",
    "fontSize": "13px",
    "cursor": "pointer",
    "border": "none",
    "_hover": {"backgroundColor": "var(--bg-tertiary)", "color": "var(--text-primary)"},
}

_btn_danger = {
    "backgroundColor": "var(--error)",
    "color": "white",
    "borderRadius": "6px",
    "padding": "8px 16px",
    "fontSize": "13px",
    "fontWeight": "500",
    "cursor": "pointer",
    "border": "none",
    "_hover": {"opacity": "0.9"},
}

_input_style = {
    "backgroundColor": "var(--bg-primary)",
    "border": "1px solid var(--border-subtle)",
    "borderRadius": "6px",
    "padding": "8px 12px",
    "fontSize": "14px",
    "color": "var(--text-primary)",
    "width": "100%",
    "_focus": {"borderColor": "var(--accent)", "outline": "none"},
}

_textarea_style = {
    **_input_style,
    "minHeight": "120px",
    "resize": "vertical",
    "fontFamily": "var(--font-mono)",
}

_label_style = {
    "fontSize": "12px",
    "fontWeight": "500",
    "color": "var(--text-secondary)",
    "marginBottom": "4px",
}

_badge_style = {
    "padding": "2px 8px",
    "borderRadius": "4px",
    "fontSize": "11px",
    "fontWeight": "500",
    "backgroundColor": "var(--bg-tertiary)",
    "color": "var(--text-secondary)",
}


# -- Empty State --

def _empty_state() -> rx.Component:
    return rx.center(
        rx.vstack(
            rx.image(src=rx.cond(AppState.is_dark, "/logos/icon-transparent.svg", "/logos/icon-transparent-dark.svg"), width="48px", height="48px", style={"opacity": "0.25"}),
            rx.text(
                _t("No skills yet. Create your first skill.", "עדיין אין מיומנויות. צור את המיומנות הראשונה שלך."),
                style={"color": "var(--text-muted)", "fontSize": "14px"},
            ),
            rx.el.button(
                rx.hstack(
                    rx.icon(tag="plus", size=14),
                    _t("New Skill", "מיומנות חדשה"),
                    spacing="2",
                    align="center",
                ),
                on_click=SkillsState.open_create_form,
                style=_btn_primary,
            ),
            spacing="3",
            align="center",
            style={"padding": "60px 0"},
        ),
        style={"width": "100%"},
    )


# -- List View --

def _skill_row(skill: dict) -> rx.Component:
    """A single row in the skills table."""
    return rx.el.tr(
        rx.el.td(
            rx.vstack(
                rx.text(
                    skill["name"],
                    style={
                        "fontWeight": "500",
                        "color": "var(--text-primary)",
                        "fontSize": "14px",
                    },
                ),
                rx.cond(
                    skill["description"] != "",
                    rx.text(
                        skill["description"],
                        style={
                            "color": "var(--text-muted)",
                            "fontSize": "12px",
                            "overflow": "hidden",
                            "textOverflow": "ellipsis",
                            "whiteSpace": "nowrap",
                            "maxWidth": "300px",
                        },
                    ),
                    rx.fragment(),
                ),
                spacing="0",
            ),
            style={"padding": "10px 12px"},
        ),
        rx.el.td(
            rx.cond(
                skill["category"] != "",
                rx.el.span(skill["category"], style=_badge_style),
                rx.text("—", style={"color": "var(--text-muted)", "fontSize": "12px"}),
            ),
            style={"padding": "10px 12px"},
        ),
        rx.el.td(
            rx.cond(
                skill["triggers"] != "",
                rx.text(
                    skill["triggers"],
                    style={"color": "var(--text-secondary)", "fontSize": "12px", "fontFamily": "var(--font-mono)"},
                ),
                rx.text("—", style={"color": "var(--text-muted)", "fontSize": "12px"}),
            ),
            style={"padding": "10px 12px"},
        ),
        rx.el.td(
            rx.text(
                skill["updated_at"],
                style={"color": "var(--text-muted)", "fontSize": "12px"},
            ),
            style={"padding": "10px 12px"},
        ),
        on_click=SkillsState.view_skill(skill["id"]),
        style={
            "cursor": "pointer",
            "borderBottom": "1px solid var(--border-subtle)",
            "transition": "background 150ms ease",
            "_hover": {"backgroundColor": "var(--bg-tertiary)"},
        },
    )


def _list_view() -> rx.Component:
    """Skills list with table, search, and filters."""
    return rx.vstack(
        # Header
        rx.hstack(
            rx.vstack(
                rx.heading(
                    _t("Skills", "מיומנויות"),
                    size="6",
                    weight="bold",
                    style={"color": "var(--text-primary)"},
                ),
                rx.text(
                    rx.cond(
                        SkillsState.total_count > 0,
                        SkillsState.total_count.to(str) + rx.cond(AppState.language == "he", " מיומנויות", " skills"),
                        _t("No skills", "אין מיומנויות"),
                    ),
                    style={"color": "var(--text-muted)", "fontSize": "13px"},
                ),
                spacing="1",
            ),
            rx.spacer(),
            rx.el.button(
                rx.hstack(
                    rx.icon(tag="plus", size=14),
                    _t("New Skill", "מיומנות חדשה"),
                    spacing="2",
                    align="center",
                ),
                on_click=SkillsState.open_create_form,
                style=_btn_primary,
            ),
            width="100%",
            align="center",
        ),
        # Search and filters
        rx.hstack(
            rx.el.input(
                placeholder=rx.cond(AppState.language == "he", "...חיפוש מיומנויות", "Search skills..."),
                value=SkillsState.search_query,
                on_change=SkillsState.set_search,
                style={
                    **_input_style,
                    "maxWidth": "300px",
                },
            ),
            rx.el.select(
                rx.el.option(_t("All Categories", "כל הקטגוריות"), value="all"),
                rx.el.option("development", value="development"),
                rx.el.option("research", value="research"),
                rx.el.option("writing", value="writing"),
                rx.el.option("automation", value="automation"),
                value=rx.cond(SkillsState.filter_category == "", "all", SkillsState.filter_category),
                on_change=SkillsState.set_filter,
                style={
                    **_input_style,
                    "maxWidth": "180px",
                    "cursor": "pointer",
                },
            ),
            spacing="3",
            width="100%",
        ),
        # Table or empty state
        rx.cond(
            SkillsState.total_count > 0,
            rx.box(
                rx.el.table(
                    rx.el.thead(
                        rx.el.tr(
                            rx.el.th(
                                _t("Name", "שם"),
                                style={"padding": "8px 12px", "fontSize": "12px", "fontWeight": "500", "color": "var(--text-secondary)", "textAlign": "start"},
                            ),
                            rx.el.th(
                                _t("Category", "קטגוריה"),
                                style={"padding": "8px 12px", "fontSize": "12px", "fontWeight": "500", "color": "var(--text-secondary)", "textAlign": "start"},
                            ),
                            rx.el.th(
                                _t("Triggers", "טריגרים"),
                                style={"padding": "8px 12px", "fontSize": "12px", "fontWeight": "500", "color": "var(--text-secondary)", "textAlign": "start"},
                            ),
                            rx.el.th(
                                _t("Updated", "עודכן"),
                                style={"padding": "8px 12px", "fontSize": "12px", "fontWeight": "500", "color": "var(--text-secondary)", "textAlign": "start"},
                            ),
                            style={"borderBottom": "1px solid var(--border-subtle)", "backgroundColor": "var(--bg-tertiary)"},
                        ),
                    ),
                    rx.el.tbody(
                        rx.foreach(SkillsState.skills, _skill_row),
                    ),
                    style={"width": "100%", "borderCollapse": "collapse"},
                ),
                style={
                    **_card_style,
                    "padding": "0",
                    "overflow": "hidden",
                },
            ),
            _empty_state(),
        ),
        spacing="4",
        width="100%",
    )


# -- Detail View --

def _detail_view() -> rx.Component:
    """Skill detail view with content and metadata."""
    return rx.vstack(
        # Back button + actions
        rx.hstack(
            rx.el.button(
                rx.hstack(
                    rx.icon(tag="arrow-left", size=14),
                    _t("Back", "חזרה"),
                    spacing="2",
                    align="center",
                ),
                on_click=SkillsState.go_back,
                style=_btn_ghost,
            ),
            rx.spacer(),
            rx.hstack(
                rx.el.button(
                    rx.hstack(
                        rx.icon(tag="pencil", size=14),
                        _t("Edit", "עריכה"),
                        spacing="2",
                        align="center",
                    ),
                    on_click=SkillsState.open_edit_form,
                    style=_btn_secondary,
                ),
                rx.el.button(
                    rx.hstack(
                        rx.icon(tag="trash-2", size=14),
                        _t("Delete", "מחיקה"),
                        spacing="2",
                        align="center",
                    ),
                    on_click=SkillsState.confirm_delete(
                        SkillsState.current_skill["id"],
                        SkillsState.current_skill["name"],
                    ),
                    style={**_btn_ghost, "color": "var(--error)", "_hover": {"backgroundColor": "var(--error-subtle)", "color": "var(--error)"}},
                ),
                spacing="2",
            ),
            width="100%",
            align="center",
        ),
        # Title
        rx.heading(
            SkillsState.current_skill["name"],
            size="7",
            weight="bold",
            style={"color": "var(--text-primary)"},
        ),
        # Metadata
        rx.hstack(
            rx.cond(
                SkillsState.current_skill["category"] != "",
                rx.el.span(
                    SkillsState.current_skill["category"],
                    style={**_badge_style, "backgroundColor": "var(--accent-subtle)", "color": "var(--accent)"},
                ),
                rx.fragment(),
            ),
            rx.cond(
                SkillsState.current_skill["triggers"] != "",
                rx.text(
                    SkillsState.current_skill["triggers"],
                    style={"fontSize": "12px", "color": "var(--text-secondary)", "fontFamily": "var(--font-mono)"},
                ),
                rx.fragment(),
            ),
            rx.text(
                SkillsState.current_skill["updated_at"],
                style={"fontSize": "12px", "color": "var(--text-muted)"},
            ),
            spacing="3",
            align="center",
            style={"flexWrap": "wrap"},
        ),
        # Description
        rx.cond(
            SkillsState.current_skill["description"] != "",
            rx.text(
                SkillsState.current_skill["description"],
                style={"color": "var(--text-secondary)", "fontSize": "14px"},
            ),
            rx.fragment(),
        ),
        # Tags
        rx.cond(
            SkillsState.current_skill["tags"] != "",
            rx.hstack(
                rx.icon(tag="tag", size=12, style={"color": "var(--text-muted)"}),
                rx.text(
                    SkillsState.current_skill["tags"],
                    style={"fontSize": "12px", "color": "var(--text-muted)"},
                ),
                spacing="1",
                align="center",
            ),
            rx.fragment(),
        ),
        # Content
        rx.cond(
            SkillsState.current_skill["content"] != "",
            rx.box(
                rx.markdown(
                    SkillsState.current_skill["content"],
                ),
                style={
                    **_card_style,
                    "padding": "20px",
                    "lineHeight": "1.6",
                    "fontSize": "14px",
                },
            ),
            rx.center(
                rx.text(
                    _t("No content", "אין תוכן"),
                    style={"color": "var(--text-muted)", "fontSize": "14px", "padding": "40px 0"},
                ),
            ),
        ),
        # File path
        rx.cond(
            SkillsState.current_skill["file_path"] != "",
            rx.hstack(
                rx.icon(tag="file", size=12, style={"color": "var(--text-muted)"}),
                rx.text(
                    SkillsState.current_skill["file_path"],
                    style={"fontSize": "12px", "color": "var(--text-muted)", "fontFamily": "var(--font-mono)"},
                ),
                spacing="1",
                align="center",
            ),
            rx.fragment(),
        ),
        spacing="4",
        width="100%",
    )


# -- Form View --

def _form_view() -> rx.Component:
    """Create/Edit skill form."""
    return rx.vstack(
        # Header
        rx.hstack(
            rx.el.button(
                rx.hstack(
                    rx.icon(tag="arrow-left", size=14),
                    _t("Back", "חזרה"),
                    spacing="2",
                    align="center",
                ),
                on_click=SkillsState.go_back,
                style=_btn_ghost,
            ),
            rx.spacer(),
            rx.heading(
                rx.cond(
                    SkillsState.editing_id != "",
                    _t("Edit Skill", "עריכת מיומנות"),
                    _t("New Skill", "מיומנות חדשה"),
                ),
                size="5",
                weight="bold",
                style={"color": "var(--text-primary)"},
            ),
            rx.spacer(),
            width="100%",
            align="center",
        ),
        # Form fields
        rx.box(
            rx.vstack(
                # Name
                rx.vstack(
                    rx.text(_t("Name", "שם"), style=_label_style),
                    rx.el.input(
                        value=SkillsState.form_name,
                        on_change=SkillsState.set_form_name,
                        placeholder=rx.cond(AppState.language == "he", "שם המיומנות", "Skill name"),
                        style=_input_style,
                    ),
                    spacing="1",
                    width="100%",
                ),
                # Description
                rx.vstack(
                    rx.text(_t("Description", "תיאור"), style=_label_style),
                    rx.el.input(
                        value=SkillsState.form_description,
                        on_change=SkillsState.set_form_description,
                        placeholder=rx.cond(AppState.language == "he", "תיאור קצר", "Short description"),
                        style=_input_style,
                    ),
                    spacing="1",
                    width="100%",
                ),
                # Category + Triggers row
                rx.hstack(
                    rx.vstack(
                        rx.text(_t("Category", "קטגוריה"), style=_label_style),
                        rx.el.input(
                            value=SkillsState.form_category,
                            on_change=SkillsState.set_form_category,
                            placeholder="development, research...",
                            style=_input_style,
                        ),
                        spacing="1",
                        flex="1",
                    ),
                    rx.vstack(
                        rx.text(_t("Triggers", "טריגרים"), style=_label_style),
                        rx.el.input(
                            value=SkillsState.form_triggers,
                            on_change=SkillsState.set_form_triggers,
                            placeholder="/skill-name",
                            style=_input_style,
                        ),
                        spacing="1",
                        flex="1",
                    ),
                    spacing="3",
                    width="100%",
                ),
                # Tags + File Path row
                rx.hstack(
                    rx.vstack(
                        rx.text(_t("Tags", "תגיות"), style=_label_style),
                        rx.el.input(
                            value=SkillsState.form_tags,
                            on_change=SkillsState.set_form_tags,
                            placeholder="tag1, tag2, tag3",
                            style=_input_style,
                        ),
                        spacing="1",
                        flex="1",
                    ),
                    rx.vstack(
                        rx.text(_t("File Path", "נתיב קובץ"), style=_label_style),
                        rx.el.input(
                            value=SkillsState.form_file_path,
                            on_change=SkillsState.set_form_file_path,
                            placeholder="path/to/SKILL.md",
                            style={**_input_style, "fontFamily": "var(--font-mono)"},
                        ),
                        spacing="1",
                        flex="1",
                    ),
                    spacing="3",
                    width="100%",
                ),
                # Content
                rx.vstack(
                    rx.text(_t("Content", "תוכן"), style=_label_style),
                    rx.el.textarea(
                        value=SkillsState.form_content,
                        on_change=SkillsState.set_form_content,
                        placeholder=rx.cond(AppState.language == "he", "...תוכן המיומנות (מרקדאון)", "Skill content (markdown)..."),
                        style={**_textarea_style, "minHeight": "240px"},
                    ),
                    spacing="1",
                    width="100%",
                ),
                # Actions
                rx.hstack(
                    rx.el.button(
                        _t("Cancel", "ביטול"),
                        on_click=SkillsState.go_back,
                        style=_btn_secondary,
                    ),
                    rx.el.button(
                        rx.hstack(
                            rx.icon(tag="save", size=14),
                            _t("Save", "שמירה"),
                            spacing="2",
                            align="center",
                        ),
                        on_click=SkillsState.save_skill,
                        style=_btn_primary,
                    ),
                    spacing="3",
                    justify="end",
                    width="100%",
                ),
                spacing="4",
                width="100%",
            ),
            style={
                **_card_style,
                "padding": "24px",
                "maxWidth": "700px",
            },
        ),
        spacing="4",
        width="100%",
    )


# -- Delete Dialog --

def _delete_dialog() -> rx.Component:
    """Delete confirmation dialog."""
    return rx.cond(
        SkillsState.show_delete_dialog,
        rx.box(
            rx.box(
                rx.vstack(
                    rx.hstack(
                        rx.icon(tag="triangle-alert", size=20, style={"color": "var(--error)"}),
                        rx.heading(
                            _t("Delete Skill", "מחיקת מיומנות"),
                            size="4",
                            weight="bold",
                            style={"color": "var(--text-primary)"},
                        ),
                        spacing="2",
                        align="center",
                    ),
                    rx.text(
                        rx.cond(
                            AppState.language == "he",
                            "האם אתה בטוח שברצונך למחוק את \"" + SkillsState.delete_target_name + "\"?",
                            "Are you sure you want to delete \"" + SkillsState.delete_target_name + "\"?",
                        ),
                        style={"color": "var(--text-secondary)", "fontSize": "14px"},
                    ),
                    rx.hstack(
                        rx.el.button(
                            _t("Cancel", "ביטול"),
                            on_click=SkillsState.cancel_delete,
                            style=_btn_secondary,
                        ),
                        rx.el.button(
                            _t("Delete", "מחיקה"),
                            on_click=SkillsState.execute_delete,
                            style=_btn_danger,
                        ),
                        spacing="3",
                        justify="end",
                        width="100%",
                    ),
                    spacing="4",
                ),
                style={
                    "backgroundColor": "var(--bg-secondary)",
                    "border": "1px solid var(--border-subtle)",
                    "borderRadius": "12px",
                    "padding": "24px",
                    "maxWidth": "400px",
                    "width": "90%",
                    "boxShadow": "var(--shadow-xl)",
                },
            ),
            style={
                "position": "fixed",
                "top": "0",
                "left": "0",
                "right": "0",
                "bottom": "0",
                "display": "flex",
                "alignItems": "center",
                "justifyContent": "center",
                "backgroundColor": "rgba(0, 0, 0, 0.5)",
                "zIndex": "1000",
            },
            on_click=SkillsState.cancel_delete,
        ),
        rx.fragment(),
    )


# -- Main page component --

def skills_page() -> rx.Component:
    """Skills page content -- switches between list, detail, and form views."""
    return rx.box(
        rx.cond(
            SkillsState.view == "list",
            _list_view(),
            rx.cond(
                SkillsState.view == "detail",
                _detail_view(),
                _form_view(),
            ),
        ),
        _delete_dialog(),
        on_mount=SkillsState.load_skills,
        width="100%",
    )
