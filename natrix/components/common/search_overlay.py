"""Global search overlay -- Ctrl+K command palette style search."""

import reflex as rx

from natrix.state.app_state import AppState
from natrix.state.search_state import SearchState


def _t(en: str, he: str) -> rx.Component:
    return rx.cond(AppState.language == "he", he, en)


def _module_badge(module: rx.Var) -> rx.Component:
    """Module type badge."""
    return rx.match(
        module,
        ("skill", rx.text("Skill", style={"fontSize": "10px", "padding": "1px 6px", "borderRadius": "3px", "backgroundColor": "var(--accent-subtle)", "color": "var(--accent)"})),
        ("project", rx.text("Project", style={"fontSize": "10px", "padding": "1px 6px", "borderRadius": "3px", "backgroundColor": "rgba(34, 197, 94, 0.15)", "color": "var(--success)"})),
        ("prompt", rx.text("Prompt", style={"fontSize": "10px", "padding": "1px 6px", "borderRadius": "3px", "backgroundColor": "rgba(251, 191, 36, 0.15)", "color": "var(--warning)"})),
        ("knowledge", rx.text("Knowledge", style={"fontSize": "10px", "padding": "1px 6px", "borderRadius": "3px", "backgroundColor": "rgba(59, 130, 246, 0.15)", "color": "var(--info)"})),
        rx.text(module, style={"fontSize": "10px", "padding": "1px 6px", "borderRadius": "3px", "backgroundColor": "var(--bg-tertiary)", "color": "var(--text-muted)"}),
    )


def _search_result_item(result: dict) -> rx.Component:
    """A single search result row."""
    return rx.link(
        rx.hstack(
            rx.icon(tag=result["icon"].to(str), size=16, style={"color": "var(--text-muted)", "flexShrink": "0"}),
            rx.vstack(
                rx.hstack(
                    rx.text(
                        result["title"],
                        style={"fontWeight": "500", "fontSize": "13px", "color": "var(--text-primary)"},
                    ),
                    _module_badge(result["module"]),
                    spacing="2",
                    align="center",
                ),
                rx.cond(
                    result["excerpt"] != "",
                    rx.text(
                        result["excerpt"],
                        style={
                            "fontSize": "11px",
                            "color": "var(--text-muted)",
                            "overflow": "hidden",
                            "textOverflow": "ellipsis",
                            "whiteSpace": "nowrap",
                            "maxWidth": "400px",
                        },
                    ),
                    rx.fragment(),
                ),
                spacing="0",
            ),
            spacing="3",
            align="center",
            style={
                "padding": "8px 12px",
                "borderRadius": "6px",
                "cursor": "pointer",
                "width": "100%",
                "_hover": {"backgroundColor": "var(--bg-tertiary)"},
            },
        ),
        href=result["route"].to(str),
        on_click=SearchState.close_search,
        style={"textDecoration": "none", "width": "100%"},
    )


def search_overlay() -> rx.Component:
    """Global search overlay (Ctrl+K command palette)."""
    return rx.cond(
        SearchState.search_open,
        rx.box(
            # Backdrop
            rx.box(
                style={
                    "position": "fixed",
                    "top": "0",
                    "left": "0",
                    "right": "0",
                    "bottom": "0",
                    "backgroundColor": "rgba(0,0,0,0.5)",
                    "zIndex": "200",
                },
                on_click=SearchState.close_search,
            ),
            # Search panel
            rx.box(
                rx.vstack(
                    # Header with logo
                    rx.hstack(
                        rx.image(
                            src=rx.cond(AppState.is_dark, "/logos/icon-transparent.svg", "/logos/icon-transparent-dark.svg"),
                            width="20px",
                            height="20px",
                        ),
                        rx.text(
                            "NatriX",
                            style={
                                "fontSize": "13px",
                                "fontWeight": "300",
                                "letterSpacing": "3px",
                                "color": rx.cond(AppState.is_dark, "#00FF41", "#00802A"),
                                "fontFamily": "'Segoe UI', 'Helvetica Neue', Arial, sans-serif",
                            },
                        ),
                        spacing="2",
                        align="center",
                        style={
                            "padding": "8px 16px",
                            "borderBottom": "1px solid var(--border-subtle)",
                            "backgroundColor": "var(--bg-tertiary)",
                        },
                    ),
                    # Search input
                    rx.hstack(
                        rx.icon(tag="search", size=18, style={"color": "var(--text-muted)", "flexShrink": "0"}),
                        rx.el.input(
                            placeholder=rx.cond(
                                AppState.language == "he",
                                "...חיפוש בכל המודולים",
                                "Search across all modules...",
                            ),
                            value=SearchState.search_query,
                            on_change=SearchState.set_search_query,
                            auto_focus=True,
                            style={
                                "backgroundColor": "transparent",
                                "border": "none",
                                "outline": "none",
                                "fontSize": "15px",
                                "color": "var(--text-primary)",
                                "width": "100%",
                                "padding": "4px 0",
                            },
                        ),
                        rx.cond(
                            SearchState.search_query != "",
                            rx.box(
                                rx.icon(tag="x", size=14, style={"color": "var(--text-muted)"}),
                                on_click=SearchState.set_search_query(""),
                                style={"cursor": "pointer", "padding": "4px"},
                            ),
                            rx.fragment(),
                        ),
                        spacing="2",
                        align="center",
                        style={
                            "padding": "12px 16px",
                            "borderBottom": "1px solid var(--border-subtle)",
                        },
                    ),
                    # Results
                    rx.cond(
                        SearchState.has_query,
                        rx.cond(
                            SearchState.has_results,
                            rx.box(
                                rx.foreach(SearchState.search_results, _search_result_item),
                                style={
                                    "padding": "8px",
                                    "maxHeight": "400px",
                                    "overflow": "auto",
                                },
                            ),
                            rx.box(
                                rx.text(
                                    _t("No results found", "לא נמצאו תוצאות"),
                                    style={"color": "var(--text-muted)", "fontSize": "13px", "textAlign": "center"},
                                ),
                                style={"padding": "24px"},
                            ),
                        ),
                        rx.box(
                            rx.text(
                                _t("Type to search skills, projects, prompts, and knowledge",
                                   "הקלד לחיפוש מיומנויות, פרויקטים, פרומפטים ומאגר ידע"),
                                style={"color": "var(--text-muted)", "fontSize": "12px", "textAlign": "center"},
                            ),
                            style={"padding": "24px"},
                        ),
                    ),
                    # Footer
                    rx.hstack(
                        rx.text(
                            _t("ESC to close", "ESC לסגירה"),
                            style={"fontSize": "11px", "color": "var(--text-muted)"},
                        ),
                        rx.cond(
                            SearchState.has_results,
                            rx.text(
                                SearchState.result_count.to(str) + _t(" results", " תוצאות"),
                                style={"fontSize": "11px", "color": "var(--text-muted)"},
                            ),
                            rx.fragment(),
                        ),
                        spacing="3",
                        justify="between",
                        style={
                            "padding": "8px 16px",
                            "borderTop": "1px solid var(--border-subtle)",
                        },
                        width="100%",
                    ),
                    spacing="0",
                ),
                style={
                    "position": "fixed",
                    "top": "15%",
                    "left": "50%",
                    "transform": "translateX(-50%)",
                    "width": "90%",
                    "maxWidth": "560px",
                    "backgroundColor": "var(--bg-secondary)",
                    "border": "1px solid var(--border-subtle)",
                    "borderRadius": "12px",
                    "boxShadow": "0 20px 60px rgba(0,0,0,0.3)",
                    "zIndex": "201",
                    "overflow": "hidden",
                },
            ),
        ),
        rx.fragment(),
    )
