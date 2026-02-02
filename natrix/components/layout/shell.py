"""NatriX layout shell -- wraps all pages with sidebar + topbar."""

import reflex as rx

from natrix.state.app_state import AppState
from natrix.state.search_state import SearchState
from natrix.components.layout.sidebar import sidebar
from natrix.components.layout.topbar import topbar
from natrix.components.common.search_overlay import search_overlay


# JavaScript for Ctrl+K keyboard shortcut
_CTRL_K_SCRIPT = """
document.addEventListener('keydown', function(e) {
    if ((e.ctrlKey || e.metaKey) && e.key === 'k') {
        e.preventDefault();
        // Dispatch a Reflex event to open search
        const event = new CustomEvent('open_search');
        document.dispatchEvent(event);
    }
    if (e.key === 'Escape') {
        const event = new CustomEvent('close_search');
        document.dispatchEvent(event);
    }
});
"""


def layout_shell(content: rx.Component) -> rx.Component:
    """Main layout: sidebar + (topbar + content area).

    Handles RTL by reversing the flex direction.
    """
    return rx.box(
        rx.hstack(
            sidebar(),
            rx.box(
                topbar(),
                rx.box(
                    content,
                    style={
                        "padding": "24px",
                        "flex": "1",
                        "overflow": "auto",
                        "maxWidth": "1200px",
                    },
                ),
                style={
                    "flex": "1",
                    "display": "flex",
                    "flexDirection": "column",
                    "height": "100vh",
                    "overflow": "hidden",
                    "marginLeft": rx.cond(
                        AppState.is_rtl,
                        "0",
                        rx.cond(
                            AppState.sidebar_collapsed, "64px", "240px"
                        ),
                    ),
                    "marginRight": rx.cond(
                        AppState.is_rtl,
                        rx.cond(
                            AppState.sidebar_collapsed, "64px", "240px"
                        ),
                        "0",
                    ),
                    "transition": "margin 200ms ease-out",
                },
            ),
            spacing="0",
            style={
                "width": "100%",
                "flexDirection": rx.cond(
                    AppState.is_rtl, "row-reverse", "row"
                ),
            },
        ),
        # Global search overlay
        search_overlay(),
        # Ctrl+K script
        rx.script(_CTRL_K_SCRIPT),
        style={
            "minHeight": "100vh",
            "backgroundColor": "var(--bg-primary)",
        },
        dir=AppState.dir,
        class_name=rx.cond(AppState.is_dark, "dark", ""),
    )
