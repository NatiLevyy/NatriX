"""Dashboard page -- home with stats, agent status, and recent items."""

import reflex as rx

from natrix.state.app_state import AppState
from natrix.state.dashboard_state import DashboardState


def _t(en: str, he: str) -> rx.Component:
    return rx.cond(AppState.language == "he", he, en)


_card_style = {"backgroundColor": "var(--bg-secondary)", "border": "1px solid var(--border-subtle)", "borderRadius": "8px", "padding": "16px"}


def _stat_card(label: rx.Component, count: rx.Var, icon_tag: str, route: str) -> rx.Component:
    return rx.link(
        rx.box(
            rx.hstack(
                rx.box(rx.icon(tag=icon_tag, size=18, style={"color": "var(--accent)"}), style={"padding": "8px", "borderRadius": "6px", "backgroundColor": "var(--accent-subtle)"}),
                rx.vstack(
                    rx.text(count.to(str), style={"fontSize": "24px", "fontWeight": "700", "color": "var(--text-primary)", "lineHeight": "1"}),
                    rx.text(label, style={"fontSize": "12px", "color": "var(--text-muted)"}),
                    spacing="1",
                ),
                spacing="3", align="center",
            ),
            style={**_card_style, "cursor": "pointer", "transition": "border-color 150ms ease", "_hover": {"borderColor": "var(--accent-subtle-border)"}},
        ),
        href=route,
        style={"textDecoration": "none", "flex": "1", "minWidth": "150px"},
    )


def _recent_item(item: dict) -> rx.Component:
    return rx.hstack(
        rx.icon(tag=item["icon"].to(str), size=14, style={"color": "var(--text-muted)"}),
        rx.vstack(
            rx.text(item["name"].to(str), style={"fontWeight": "500", "color": "var(--text-primary)", "fontSize": "13px"}),
            rx.text(item["type"].to(str) + " · " + item["updated_at"].to(str), style={"fontSize": "11px", "color": "var(--text-muted)"}),
            spacing="0",
        ),
        spacing="3",
        align="center",
        style={"padding": "8px 0", "borderBottom": "1px solid var(--border-subtle)"},
    )


def dashboard_page() -> rx.Component:
    return rx.box(
        rx.vstack(
            # Title with logo
            rx.hstack(
                rx.image(
                    src=rx.cond(AppState.is_dark, "/logos/icon-transparent.svg", "/logos/icon-transparent-dark.svg"),
                    width="42px",
                    height="42px",
                    style={"opacity": "0.9"},
                ),
                rx.vstack(
                    rx.heading(_t("Dashboard", "לוח בקרה"), size="7", weight="bold", style={"color": "var(--text-primary)"}),
                    rx.text(_t("AI Development Command Center", "מרכז פיקוד פיתוח AI"), style={"color": "var(--text-secondary)", "fontSize": "14px"}),
                    spacing="1",
                ),
                spacing="3",
                align="center",
            ),

            # Agent status
            rx.box(
                rx.hstack(
                    rx.box(style={"width": "8px", "height": "8px", "borderRadius": "50%", "backgroundColor": rx.cond(DashboardState.active_sessions > 0, "var(--success)", "var(--text-muted)")}),
                    rx.text(
                        rx.cond(
                            DashboardState.active_sessions > 0,
                            DashboardState.active_sessions.to(str) + _t(" active agent(s)", " סוכנים פעילים"),
                            _t("No active agents", "אין סוכנים פעילים"),
                        ),
                        style={"fontSize": "13px", "color": "var(--text-secondary)"},
                    ),
                    spacing="2", align="center",
                ),
                style={**_card_style, "padding": "12px 16px"},
            ),

            # Stats grid
            rx.hstack(
                _stat_card(_t("Skills", "מיומנויות"), DashboardState.skill_count, "zap", "/skills"),
                _stat_card(_t("Projects", "פרויקטים"), DashboardState.project_count, "folder", "/projects"),
                _stat_card(_t("Prompts", "פרומפטים"), DashboardState.prompt_count, "message-square", "/prompts"),
                _stat_card(_t("Knowledge", "מאגר ידע"), DashboardState.knowledge_count, "book-open", "/knowledge"),
                spacing="3",
                style={"flexWrap": "wrap"},
            ),

            # Recent items
            rx.vstack(
                rx.heading(_t("Recent Items", "פריטים אחרונים"), size="4", weight="medium", style={"color": "var(--text-primary)"}),
                rx.cond(
                    DashboardState.recent_items.length() > 0,
                    rx.box(rx.foreach(DashboardState.recent_items, _recent_item), style={**_card_style, "padding": "12px 16px"}),
                    rx.text(_t("No recent activity", "אין פעילות אחרונה"), style={"color": "var(--text-muted)", "fontSize": "14px", "padding": "20px 0"}),
                ),
                spacing="2",
                width="100%",
            ),

            spacing="5",
            width="100%",
        ),
        on_mount=DashboardState.load_dashboard,
        width="100%",
    )
