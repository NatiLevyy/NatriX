"""NatriX top bar component -- search, language toggle, theme toggle."""

import reflex as rx

from natrix.state.app_state import AppState
from natrix.state.search_state import SearchState


def _lang_toggle() -> rx.Component:
    """Language toggle button (EN/HE)."""
    return rx.box(
        rx.cond(
            AppState.language == "en",
            rx.text("EN", style={"fontSize": "12px", "fontWeight": "600"}),
            rx.text("HE", style={"fontSize": "12px", "fontWeight": "600"}),
        ),
        on_click=AppState.toggle_language,
        style={
            "padding": "4px 10px",
            "borderRadius": "6px",
            "cursor": "pointer",
            "color": "var(--text-secondary)",
            "border": "1px solid var(--border)",
            "fontSize": "12px",
            "fontWeight": "600",
            "userSelect": "none",
            "_hover": {
                "backgroundColor": "var(--bg-tertiary)",
                "color": "var(--text-primary)",
            },
        },
    )


def _theme_toggle() -> rx.Component:
    """Theme toggle button (sun/moon icon)."""
    return rx.box(
        rx.cond(
            AppState.is_dark,
            rx.icon(tag="sun", size=18, style={"color": "var(--text-secondary)"}),
            rx.icon(tag="moon", size=18, style={"color": "var(--text-secondary)"}),
        ),
        on_click=AppState.toggle_theme,
        style={
            "padding": "6px",
            "borderRadius": "6px",
            "cursor": "pointer",
            "_hover": {
                "backgroundColor": "var(--bg-tertiary)",
            },
        },
    )


def _search_bar() -> rx.Component:
    """Search bar -- clicks to open the search overlay."""
    return rx.hstack(
        rx.icon(tag="search", size=16, style={"color": "var(--text-muted)"}),
        rx.text(
            rx.cond(
                AppState.language == "he",
                "...\u05d7\u05d9\u05e4\u05d5\u05e9",
                "Search...",
            ),
            style={
                "color": "var(--text-muted)",
                "fontSize": "13px",
            },
        ),
        rx.spacer(),
        rx.text(
            "Ctrl+K",
            style={
                "color": "var(--text-muted)",
                "fontSize": "11px",
                "fontFamily": "var(--font-mono)",
                "padding": "2px 6px",
                "borderRadius": "4px",
                "border": "1px solid var(--border)",
            },
        ),
        spacing="2",
        align="center",
        on_click=SearchState.open_search,
        style={
            "padding": "6px 12px",
            "borderRadius": "6px",
            "border": "1px solid var(--border)",
            "backgroundColor": "var(--bg-primary)",
            "cursor": "pointer",
            "minWidth": "240px",
            "maxWidth": "400px",
            "flex": "1",
            "_hover": {
                "borderColor": "var(--accent)",
            },
        },
    )


def topbar() -> rx.Component:
    """Top bar with search, language toggle, and theme toggle."""
    return rx.hstack(
        _search_bar(),
        rx.spacer(),
        rx.hstack(
            _lang_toggle(),
            _theme_toggle(),
            rx.icon(
                tag="settings",
                size=18,
                style={
                    "color": "var(--text-muted)",
                    "cursor": "pointer",
                    "_hover": {"color": "var(--text-secondary)"},
                },
            ),
            spacing="3",
            align="center",
        ),
        spacing="4",
        align="center",
        style={
            "height": "var(--topbar-height)",
            "padding": "0 24px",
            "borderBottom": "1px solid var(--border-subtle)",
            "backgroundColor": "var(--bg-secondary)",
            "width": "100%",
        },
    )
