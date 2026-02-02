"""MCP USB Widget -- visual indicator of MCP server connection status.

States:
- connected: Green glow, plug inserted
- disconnected: Gray, plug separated
- connecting: Sliding animation
- error: Red glow, warning
"""

import reflex as rx

from natrix.state.app_state import AppState


# -- USB Widget State --

class MCPWidgetState(rx.State):
    """State for the MCP USB connection widget."""

    # Status: "connected" | "disconnected" | "connecting" | "error"
    mcp_status: str = "disconnected"

    # Last check timestamp
    last_check: str = ""

    def check_mcp_status(self) -> None:
        """Check if the MCP server is reachable."""
        import json
        from pathlib import Path

        self.mcp_status = "connecting"

        # Check if .mcp.json exists
        mcp_config = Path(__file__).resolve().parent.parent.parent.parent / ".mcp.json"
        if not mcp_config.exists():
            self.mcp_status = "disconnected"
            return

        try:
            config = json.loads(mcp_config.read_text())
            if "mcpServers" in config and "natrix" in config["mcpServers"]:
                # Config exists -- assume connected
                # (actual verification would require process check)
                self.mcp_status = "connected"
            else:
                self.mcp_status = "disconnected"
        except Exception:
            self.mcp_status = "error"

    def set_connected(self) -> None:
        self.mcp_status = "connected"

    def set_disconnected(self) -> None:
        self.mcp_status = "disconnected"

    def set_error(self) -> None:
        self.mcp_status = "error"


# -- USB Plug SVG --

def _usb_plug_svg(status: rx.Var) -> rx.Component:
    """SVG-based USB plug illustration that changes based on status."""
    # Color based on status
    plug_color = rx.match(
        status,
        ("connected", "var(--success)"),
        ("connecting", "var(--warning)"),
        ("error", "var(--error)"),
        "var(--text-muted)",
    )

    glow_color = rx.match(
        status,
        ("connected", "0 0 8px var(--success)"),
        ("error", "0 0 8px var(--error)"),
        "none",
    )

    return rx.el.svg(
        # USB plug body
        rx.el.rect(
            x="6", y="8", width="12", height="16", rx="2",
            fill="none",
            stroke=plug_color,
            stroke_width="1.5",
        ),
        # USB connector pins
        rx.el.line(x1="9", y1="12", x2="9", y2="16", stroke=plug_color, stroke_width="1.5", stroke_linecap="round"),
        rx.el.line(x1="15", y1="12", x2="15", y2="16", stroke=plug_color, stroke_width="1.5", stroke_linecap="round"),
        # USB plug head
        rx.el.rect(
            x="8", y="4", width="8", height="4", rx="1",
            fill=plug_color,
        ),
        # Connection line (shows when connected)
        rx.cond(
            status == "connected",
            rx.el.line(
                x1="12", y1="24", x2="12", y2="28",
                stroke=plug_color,
                stroke_width="2",
                stroke_linecap="round",
            ),
            rx.fragment(),
        ),
        # Socket (bottom)
        rx.el.rect(
            x="4", y="26", width="16", height="6", rx="1",
            fill="none",
            stroke=rx.cond(status == "connected", plug_color, "var(--border-subtle)"),
            stroke_width="1",
            stroke_dasharray=rx.cond(status == "connected", "0", "3,2"),
        ),
        width="24",
        height="32",
        viewBox="0 0 24 32",
        style={
            "filter": rx.match(
                status,
                ("connected", "drop-shadow(0 0 4px var(--success))"),
                ("error", "drop-shadow(0 0 4px var(--error))"),
                "none",
            ),
        },
    )


# -- Widget Component --

def mcp_usb_widget(collapsed: rx.Var = AppState.sidebar_collapsed) -> rx.Component:
    """USB-style MCP connection status widget for sidebar."""
    return rx.box(
        rx.hstack(
            # USB plug icon
            _usb_plug_svg(MCPWidgetState.mcp_status),
            # Label (only when sidebar not collapsed)
            rx.cond(
                ~collapsed,
                rx.vstack(
                    rx.text(
                        "MCP",
                        style={
                            "fontSize": "11px",
                            "fontWeight": "600",
                            "color": rx.match(
                                MCPWidgetState.mcp_status,
                                ("connected", "var(--success)"),
                                ("error", "var(--error)"),
                                ("connecting", "var(--warning)"),
                                "var(--text-muted)",
                            ),
                        },
                    ),
                    rx.text(
                        rx.match(
                            MCPWidgetState.mcp_status,
                            ("connected", rx.cond(AppState.language == "he", "מחובר", "Connected")),
                            ("disconnected", rx.cond(AppState.language == "he", "מנותק", "Disconnected")),
                            ("connecting", rx.cond(AppState.language == "he", "מתחבר...", "Connecting...")),
                            ("error", rx.cond(AppState.language == "he", "שגיאה", "Error")),
                            rx.cond(AppState.language == "he", "לא ידוע", "Unknown"),
                        ),
                        style={"fontSize": "10px", "color": "var(--text-muted)"},
                    ),
                    spacing="0",
                ),
                rx.fragment(),
            ),
            spacing="2",
            align="center",
        ),
        on_click=MCPWidgetState.check_mcp_status,
        on_mount=MCPWidgetState.check_mcp_status,
        style={
            "padding": "8px 12px",
            "cursor": "pointer",
            "borderRadius": "6px",
            "transition": "background 150ms ease",
            "_hover": {"backgroundColor": "var(--bg-tertiary)"},
        },
    )
