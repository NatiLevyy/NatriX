"""NatriX sidebar navigation component."""

import reflex as rx

from natrix.state.app_state import AppState
from natrix.i18n.translations import t
from natrix.components.observability.mcp_usb_widget import mcp_usb_widget


# Navigation items: (icon_tag, translation_key, route)
NAV_ITEMS = [
    ("home", "nav.home", "/"),
    ("zap", "nav.skills", "/skills"),
    ("folder", "nav.projects", "/projects"),
    ("message-square", "nav.prompts", "/prompts"),
    ("server", "nav.mcp_servers", "/mcp"),
    ("square-check-big", "nav.tasks", "/tasks"),
    ("book-open", "nav.knowledge", "/knowledge"),
    ("activity", "nav.observability", "/observability"),
]


def _nav_icon(icon_name: str) -> rx.Component:
    """Render a Lucide icon by name."""
    return rx.icon(
        tag=icon_name,
        size=20,
        style={
            "flexShrink": "0",
            "color": "inherit",
        },
    )


def _nav_item(icon_tag: str, label_key: str, route: str) -> rx.Component:
    """Single navigation item."""
    return rx.link(
        rx.hstack(
            _nav_icon(icon_tag),
            rx.cond(
                ~AppState.sidebar_collapsed,
                rx.text(
                    rx.cond(
                        AppState.language == "he",
                        t(label_key, "he"),
                        t(label_key, "en"),
                    ),
                    style={
                        "fontSize": "13px",
                        "fontWeight": "500",
                        "whiteSpace": "nowrap",
                        "overflow": "hidden",
                        "textOverflow": "ellipsis",
                    },
                ),
                rx.fragment(),
            ),
            spacing="3",
            align="center",
            style={
                "padding": "8px 12px",
                "borderRadius": "6px",
                "cursor": "pointer",
                "color": "var(--text-secondary)",
                "width": "100%",
                "_hover": {
                    "backgroundColor": "var(--bg-tertiary)",
                    "color": "var(--text-primary)",
                },
            },
        ),
        href=route,
        underline="none",
        style={"width": "100%"},
    )


def sidebar() -> rx.Component:
    """Main sidebar navigation."""
    return rx.box(
        # Logo area
        rx.hstack(
            rx.cond(
                ~AppState.sidebar_collapsed,
                # Expanded: icon + NatriX text
                rx.hstack(
                    rx.image(
                        src=rx.cond(AppState.is_dark, "/logos/icon-transparent.svg", "/logos/icon-transparent-dark.svg"),
                        width="28px",
                        height="28px",
                    ),
                    rx.text(
                        "NatriX",
                        style={
                            "fontSize": "18px",
                            "fontWeight": "300",
                            "letterSpacing": "4px",
                            "color": rx.cond(AppState.is_dark, "#00FF41", "#00802A"),
                            "fontFamily": "'Segoe UI', 'Helvetica Neue', Arial, sans-serif",
                        },
                    ),
                    spacing="2",
                    align="center",
                ),
                # Collapsed: just the icon
                rx.image(
                    src=rx.cond(AppState.is_dark, "/logos/icon-transparent.svg", "/logos/icon-transparent-dark.svg"),
                    width="28px",
                    height="28px",
                ),
            ),
            align="center",
            justify="center",
            style={
                "height": "var(--topbar-height)",
                "padding": "0 16px",
                "borderBottom": "1px solid var(--border-subtle)",
            },
        ),
        # Navigation items
        rx.vstack(
            *[_nav_item(icon, key, route) for icon, key, route in NAV_ITEMS],
            spacing="1",
            style={
                "padding": "12px 8px",
                "flex": "1",
            },
        ),
        # MCP USB widget
        rx.box(
            mcp_usb_widget(),
            style={"padding": "4px 8px"},
        ),
        # Bottom area: collapse toggle
        rx.box(
            rx.hstack(
                rx.icon(
                    tag="panel-left-close",
                    size=18,
                    style={"color": "var(--text-muted)", "cursor": "pointer"},
                    on_click=AppState.toggle_sidebar,
                ),
                align="center",
                justify="center",
                style={
                    "padding": "12px",
                    "borderTop": "1px solid var(--border-subtle)",
                },
            ),
        ),
        style={
            "width": rx.cond(
                AppState.sidebar_collapsed, "64px", "240px"
            ),
            "minWidth": rx.cond(
                AppState.sidebar_collapsed, "64px", "240px"
            ),
            "height": "100vh",
            "backgroundColor": "var(--bg-secondary)",
            "borderRight": rx.cond(
                AppState.is_rtl,
                "none",
                "1px solid var(--border-subtle)",
            ),
            "borderLeft": rx.cond(
                AppState.is_rtl,
                "1px solid var(--border-subtle)",
                "none",
            ),
            "display": "flex",
            "flexDirection": "column",
            "position": "fixed",
            "top": "0",
            "left": rx.cond(AppState.is_rtl, "auto", "0"),
            "right": rx.cond(AppState.is_rtl, "0", "auto"),
            "zIndex": "50",
            "transition": "width 200ms ease-out, min-width 200ms ease-out",
            "overflow": "hidden",
        },
    )
