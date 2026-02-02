"""Observability page -- live agent events, session history, and tool call log."""

import reflex as rx

from natrix.state.app_state import AppState
from natrix.state.observability_state import ObservabilityState


def _t(en: str, he: str) -> rx.Component:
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

_badge_style = {
    "fontSize": "11px",
    "fontWeight": "500",
    "padding": "2px 8px",
    "borderRadius": "4px",
    "display": "inline-block",
}


# -- Status badge helper --

def _status_badge(status: rx.Var) -> rx.Component:
    """Colored badge for event/session status."""
    return rx.match(
        status,
        ("success", rx.text("success", style={**_badge_style, "backgroundColor": "var(--success)", "color": "white"})),
        ("error", rx.text("error", style={**_badge_style, "backgroundColor": "var(--error)", "color": "white"})),
        ("active", rx.text("active", style={**_badge_style, "backgroundColor": "var(--success)", "color": "white"})),
        ("completed", rx.text("completed", style={**_badge_style, "backgroundColor": "var(--info)", "color": "white"})),
        ("idle", rx.text("idle", style={**_badge_style, "backgroundColor": "var(--text-muted)", "color": "white"})),
        rx.text(status, style={**_badge_style, "backgroundColor": "var(--warning)", "color": "white"}),
    )


def _event_type_icon(event_type: rx.Var) -> rx.Component:
    """Icon for event type."""
    return rx.match(
        event_type,
        ("tool_call", rx.icon(tag="terminal", size=14, style={"color": "var(--accent)"})),
        ("tool_result", rx.icon(tag="circle-check", size=14, style={"color": "var(--success)"})),
        ("error", rx.icon(tag="circle-alert", size=14, style={"color": "var(--error)"})),
        ("session_start", rx.icon(tag="play", size=14, style={"color": "var(--success)"})),
        ("session_end", rx.icon(tag="square", size=14, style={"color": "var(--text-muted)"})),
        rx.icon(tag="activity", size=14, style={"color": "var(--text-muted)"}),
    )


# -- Agent Status Card --

def _agent_status_card() -> rx.Component:
    """Shows current agent session status."""
    return rx.box(
        rx.hstack(
            # Status dot
            rx.box(
                style={
                    "width": "10px",
                    "height": "10px",
                    "borderRadius": "50%",
                    "backgroundColor": rx.cond(
                        ObservabilityState.has_active_session,
                        "var(--success)",
                        "var(--text-muted)",
                    ),
                    "boxShadow": rx.cond(
                        ObservabilityState.has_active_session,
                        "0 0 8px var(--success)",
                        "none",
                    ),
                },
            ),
            # Status text
            rx.vstack(
                rx.text(
                    rx.cond(
                        ObservabilityState.has_active_session,
                        _t("Agent Active", "סוכן פעיל"),
                        _t("No Active Agent", "אין סוכן פעיל"),
                    ),
                    style={"fontWeight": "600", "fontSize": "14px", "color": "var(--text-primary)"},
                ),
                rx.cond(
                    ObservabilityState.has_active_session,
                    rx.text(
                        _t("Session: ", "סשן: ") + ObservabilityState.active_session_id,
                        style={"fontSize": "11px", "color": "var(--text-muted)", "fontFamily": "var(--font-mono)"},
                    ),
                    rx.fragment(),
                ),
                spacing="0",
            ),
            # Event counter
            rx.cond(
                ObservabilityState.has_active_session,
                rx.box(
                    rx.hstack(
                        rx.icon(tag="activity", size=14, style={"color": "var(--accent)"}),
                        rx.text(
                            ObservabilityState.active_event_count.to(str) + _t(" events", " אירועים"),
                            style={"fontSize": "12px", "color": "var(--text-secondary)"},
                        ),
                        spacing="1",
                        align="center",
                    ),
                ),
                rx.fragment(),
            ),
            # Refresh button
            rx.button(
                rx.icon(tag="refresh-cw", size=14),
                on_click=ObservabilityState.refresh_events,
                style={**_btn_ghost, "padding": "6px"},
            ),
            spacing="3",
            align="center",
            justify="between",
            width="100%",
        ),
        style={**_card_style, "padding": "12px 16px"},
    )


# -- Live Event Feed --

def _event_row(event: dict) -> rx.Component:
    """A single event row in the live feed."""
    return rx.box(
        rx.hstack(
            # Event type icon
            _event_type_icon(event["event_type"]),
            # Tool name
            rx.text(
                event["tool_name"],
                style={
                    "fontWeight": "500",
                    "fontSize": "13px",
                    "color": "var(--text-primary)",
                    "fontFamily": "var(--font-mono)",
                    "minWidth": "100px",
                },
            ),
            # Status badge
            _status_badge(event["status"]),
            # Duration
            rx.cond(
                event["duration_ms"],
                rx.text(
                    event["duration_ms"].to(str) + "ms",
                    style={"fontSize": "11px", "color": "var(--text-muted)", "fontFamily": "var(--font-mono)"},
                ),
                rx.fragment(),
            ),
            # Timestamp
            rx.text(
                event["timestamp"],
                style={"fontSize": "11px", "color": "var(--text-muted)", "marginLeft": "auto"},
            ),
            # Expand button
            rx.button(
                rx.icon(
                    tag=rx.cond(
                        ObservabilityState.expanded_events.contains(event["id"]),
                        "chevron-up",
                        "chevron-down",
                    ),
                    size=14,
                ),
                on_click=ObservabilityState.toggle_event(event["id"]),
                style={**_btn_ghost, "padding": "4px"},
            ),
            spacing="3",
            align="center",
            width="100%",
        ),
        # Expanded detail
        rx.cond(
            ObservabilityState.expanded_events.contains(event["id"]),
            rx.box(
                rx.vstack(
                    # Input
                    rx.cond(
                        event["tool_input"] != "",
                        rx.vstack(
                            rx.text(_t("Input", "קלט"), style={"fontSize": "11px", "fontWeight": "600", "color": "var(--text-muted)"}),
                            rx.box(
                                rx.text(
                                    event["tool_input"],
                                    style={
                                        "fontSize": "12px",
                                        "fontFamily": "var(--font-mono)",
                                        "color": "var(--text-secondary)",
                                        "whiteSpace": "pre-wrap",
                                        "wordBreak": "break-all",
                                    },
                                ),
                                style={
                                    "backgroundColor": "var(--bg-primary)",
                                    "border": "1px solid var(--border-subtle)",
                                    "borderRadius": "4px",
                                    "padding": "8px",
                                    "maxHeight": "150px",
                                    "overflow": "auto",
                                },
                            ),
                            spacing="1",
                            width="100%",
                        ),
                        rx.fragment(),
                    ),
                    # Output
                    rx.cond(
                        event["tool_output"] != "",
                        rx.vstack(
                            rx.text(_t("Output", "פלט"), style={"fontSize": "11px", "fontWeight": "600", "color": "var(--text-muted)"}),
                            rx.box(
                                rx.text(
                                    event["tool_output"],
                                    style={
                                        "fontSize": "12px",
                                        "fontFamily": "var(--font-mono)",
                                        "color": "var(--text-secondary)",
                                        "whiteSpace": "pre-wrap",
                                        "wordBreak": "break-all",
                                    },
                                ),
                                style={
                                    "backgroundColor": "var(--bg-primary)",
                                    "border": "1px solid var(--border-subtle)",
                                    "borderRadius": "4px",
                                    "padding": "8px",
                                    "maxHeight": "200px",
                                    "overflow": "auto",
                                },
                            ),
                            spacing="1",
                            width="100%",
                        ),
                        rx.fragment(),
                    ),
                    spacing="2",
                    width="100%",
                ),
                style={"paddingTop": "8px", "paddingLeft": "28px"},
            ),
            rx.fragment(),
        ),
        style={
            "padding": "8px 0",
            "borderBottom": "1px solid var(--border-subtle)",
        },
    )


def _live_view() -> rx.Component:
    """Live event feed view."""
    return rx.vstack(
        # Header
        rx.hstack(
            rx.heading(_t("Live Event Feed", "פיד אירועים חי"), size="4", weight="medium", style={"color": "var(--text-primary)"}),
            rx.text(
                ObservabilityState.live_event_count.to(str) + _t(" events", " אירועים"),
                style={"fontSize": "12px", "color": "var(--text-muted)"},
            ),
            spacing="2",
            align="center",
        ),
        # Events list
        rx.cond(
            ObservabilityState.live_event_count > 0,
            rx.box(
                rx.foreach(ObservabilityState.live_events, _event_row),
                style={**_card_style, "maxHeight": "600px", "overflow": "auto"},
            ),
            rx.box(
                rx.vstack(
                    rx.icon(tag="radio", size=32, style={"color": "var(--text-muted)"}),
                    rx.text(
                        _t("No events captured yet", "עדיין לא נלכדו אירועים"),
                        style={"color": "var(--text-muted)", "fontSize": "14px"},
                    ),
                    rx.text(
                        _t(
                            "Events will appear here when Claude Code uses tools",
                            "אירועים יופיעו כאן כש-Claude Code משתמש בכלים",
                        ),
                        style={"color": "var(--text-muted)", "fontSize": "12px"},
                    ),
                    spacing="2",
                    align="center",
                    padding="40px",
                ),
                style=_card_style,
            ),
        ),
        spacing="3",
        width="100%",
    )


# -- Session History View --

def _session_row(session: dict) -> rx.Component:
    """A single session row in history."""
    return rx.box(
        rx.hstack(
            # Status dot
            rx.box(
                style={
                    "width": "8px",
                    "height": "8px",
                    "borderRadius": "50%",
                    "backgroundColor": rx.match(
                        session["status"],
                        ("active", "var(--success)"),
                        ("completed", "var(--info)"),
                        ("error", "var(--error)"),
                        "var(--text-muted)",
                    ),
                },
            ),
            # Session info
            rx.vstack(
                rx.hstack(
                    rx.text(
                        session["id"],
                        style={"fontWeight": "500", "fontSize": "13px", "color": "var(--text-primary)", "fontFamily": "var(--font-mono)"},
                    ),
                    _status_badge(session["status"]),
                    spacing="2",
                    align="center",
                ),
                rx.hstack(
                    rx.text(
                        session["started_at"],
                        style={"fontSize": "11px", "color": "var(--text-muted)"},
                    ),
                    rx.text(
                        session["total_events"].to(str) + _t(" events", " אירועים"),
                        style={"fontSize": "11px", "color": "var(--text-muted)"},
                    ),
                    spacing="3",
                ),
                rx.cond(
                    session["summary"] != "",
                    rx.text(
                        session["summary"],
                        style={"fontSize": "12px", "color": "var(--text-secondary)"},
                    ),
                    rx.fragment(),
                ),
                spacing="1",
            ),
            # View button
            rx.button(
                rx.icon(tag="eye", size=14),
                _t("View", "צפה"),
                on_click=ObservabilityState.view_session(session["id"]),
                style=_btn_ghost,
            ),
            spacing="3",
            align="center",
            justify="between",
            width="100%",
        ),
        style={
            "padding": "12px 0",
            "borderBottom": "1px solid var(--border-subtle)",
            "cursor": "pointer",
            "_hover": {"backgroundColor": "var(--bg-tertiary)"},
        },
        on_click=ObservabilityState.view_session(session["id"]),
    )


def _history_view() -> rx.Component:
    """Session history list view."""
    return rx.vstack(
        rx.hstack(
            rx.heading(_t("Session History", "היסטוריית סשנים"), size="4", weight="medium", style={"color": "var(--text-primary)"}),
            rx.text(
                ObservabilityState.session_count.to(str) + _t(" sessions", " סשנים"),
                style={"fontSize": "12px", "color": "var(--text-muted)"},
            ),
            spacing="2",
            align="center",
        ),
        rx.cond(
            ObservabilityState.session_count > 0,
            rx.box(
                rx.foreach(ObservabilityState.sessions, _session_row),
                style={**_card_style},
            ),
            rx.text(
                _t("No sessions recorded yet", "עדיין לא נרשמו סשנים"),
                style={"color": "var(--text-muted)", "fontSize": "14px", "padding": "20px 0"},
            ),
        ),
        spacing="3",
        width="100%",
    )


# -- Session Detail View --

def _session_detail_view() -> rx.Component:
    """Detailed view of a single session with all its events."""
    return rx.vstack(
        # Back button
        rx.button(
            rx.icon(tag="arrow-left", size=14),
            _t("Back to History", "חזרה להיסטוריה"),
            on_click=ObservabilityState.go_back,
            style=_btn_ghost,
        ),
        # Session header
        rx.box(
            rx.vstack(
                rx.hstack(
                    rx.heading(
                        _t("Session: ", "סשן: ") + ObservabilityState.selected_session["id"].to(str),
                        size="4",
                        weight="medium",
                        style={"color": "var(--text-primary)", "fontFamily": "var(--font-mono)"},
                    ),
                    _status_badge(ObservabilityState.selected_session["status"].to(str)),
                    spacing="2",
                    align="center",
                ),
                rx.hstack(
                    rx.text(
                        _t("Started: ", "התחלה: ") + ObservabilityState.selected_session["started_at"].to(str),
                        style={"fontSize": "12px", "color": "var(--text-muted)"},
                    ),
                    rx.cond(
                        ObservabilityState.selected_session["ended_at"].to(str) != "",
                        rx.text(
                            _t("Ended: ", "סיום: ") + ObservabilityState.selected_session["ended_at"].to(str),
                            style={"fontSize": "12px", "color": "var(--text-muted)"},
                        ),
                        rx.fragment(),
                    ),
                    spacing="3",
                ),
                rx.text(
                    ObservabilityState.selected_session["total_events"].to(str) + _t(" total events", " אירועים סה\"כ"),
                    style={"fontSize": "12px", "color": "var(--text-secondary)"},
                ),
                spacing="1",
            ),
            style={**_card_style, "marginBottom": "8px"},
        ),
        # Events
        rx.box(
            rx.foreach(ObservabilityState.selected_events, _event_row),
            style={**_card_style, "maxHeight": "600px", "overflow": "auto"},
        ),
        spacing="3",
        width="100%",
    )


# -- Cleanup Dialog --

def _cleanup_dialog() -> rx.Component:
    """Data retention cleanup confirmation dialog."""
    return rx.cond(
        ObservabilityState.show_cleanup_dialog,
        rx.box(
            rx.box(
                rx.vstack(
                    rx.hstack(
                        rx.icon(tag="trash-2", size=18, style={"color": "var(--error)"}),
                        rx.heading(_t("Data Cleanup", "ניקוי נתונים"), size="4", weight="bold", style={"color": "var(--text-primary)"}),
                        spacing="2",
                        align="center",
                    ),
                    rx.text(
                        _t(
                            "Events older than 365 days will be permanently deleted.",
                            "אירועים ישנים מ-365 ימים יימחקו לצמיתות.",
                        ),
                        style={"fontSize": "13px", "color": "var(--text-secondary)"},
                    ),
                    rx.box(
                        rx.vstack(
                            rx.hstack(
                                rx.text(_t("Total events: ", "סה\"כ אירועים: "), style={"fontSize": "12px", "color": "var(--text-muted)"}),
                                rx.text(ObservabilityState.total_event_count.to(str), style={"fontSize": "12px", "fontWeight": "600", "color": "var(--text-primary)"}),
                                spacing="1",
                            ),
                            rx.hstack(
                                rx.text(_t("Events to delete: ", "אירועים למחיקה: "), style={"fontSize": "12px", "color": "var(--text-muted)"}),
                                rx.text(ObservabilityState.expiring_count.to(str), style={"fontSize": "12px", "fontWeight": "600", "color": "var(--error)"}),
                                spacing="1",
                            ),
                            spacing="1",
                        ),
                        style={"backgroundColor": "var(--bg-primary)", "padding": "12px", "borderRadius": "6px", "border": "1px solid var(--border-subtle)"},
                    ),
                    rx.hstack(
                        rx.button(
                            _t("Cancel", "ביטול"),
                            on_click=ObservabilityState.close_cleanup_dialog,
                            style=_btn_secondary,
                        ),
                        rx.button(
                            rx.icon(tag="trash-2", size=14),
                            _t("Delete Old Events", "מחק אירועים ישנים"),
                            on_click=ObservabilityState.execute_cleanup,
                            style={
                                "backgroundColor": "var(--error)",
                                "color": "white",
                                "borderRadius": "6px",
                                "padding": "8px 16px",
                                "fontSize": "13px",
                                "fontWeight": "500",
                                "cursor": "pointer",
                                "border": "none",
                                "_hover": {"opacity": "0.9"},
                            },
                        ),
                        spacing="2",
                        justify="end",
                        width="100%",
                    ),
                    spacing="3",
                ),
                style={
                    **_card_style,
                    "padding": "24px",
                    "maxWidth": "400px",
                    "width": "90%",
                    "boxShadow": "0 20px 60px rgba(0,0,0,0.3)",
                },
            ),
            style={
                "position": "fixed",
                "top": "0",
                "left": "0",
                "right": "0",
                "bottom": "0",
                "backgroundColor": "rgba(0,0,0,0.5)",
                "display": "flex",
                "alignItems": "center",
                "justifyContent": "center",
                "zIndex": "100",
            },
            on_click=ObservabilityState.close_cleanup_dialog,
        ),
        rx.fragment(),
    )


# -- Retention Info Banner --

def _retention_banner() -> rx.Component:
    """Warning banner when events are approaching or past retention."""
    return rx.cond(
        ObservabilityState.has_expiring_events | ObservabilityState.has_warning_events,
        rx.box(
            rx.hstack(
                rx.icon(
                    tag=rx.cond(ObservabilityState.has_expiring_events, "triangle-alert", "clock"),
                    size=16,
                    style={"color": rx.cond(ObservabilityState.has_expiring_events, "var(--error)", "var(--warning)")},
                ),
                rx.text(
                    rx.cond(
                        ObservabilityState.has_expiring_events,
                        ObservabilityState.expiring_count.to(str) + _t(
                            " events are past the 365-day retention period",
                            " אירועים עברו את תקופת השמירה של 365 ימים",
                        ),
                        ObservabilityState.warning_count.to(str) + _t(
                            " events will expire within 7 days",
                            " אירועים יפוגו בתוך 7 ימים",
                        ),
                    ),
                    style={"fontSize": "12px", "color": "var(--text-secondary)"},
                ),
                rx.button(
                    _t("Clean Up", "נקה"),
                    on_click=ObservabilityState.open_cleanup_dialog,
                    style={**_btn_ghost, "fontSize": "12px", "marginLeft": "auto"},
                ),
                spacing="2",
                align="center",
                width="100%",
            ),
            style={
                **_card_style,
                "padding": "8px 12px",
                "borderColor": rx.cond(ObservabilityState.has_expiring_events, "var(--error)", "var(--warning)"),
            },
        ),
        rx.fragment(),
    )


# -- Main Page --

def observability_page() -> rx.Component:
    """Agent observability page — Observatory micro-frontend via iframe."""
    return rx.box(
        rx.el.iframe(
            src="http://localhost:3001",
            width="100%",
            height="100%",
            style={"border": "none", "borderRadius": "8px"},
        ),
        # Script to send theme/language via postMessage
        rx.script("""
            (function() {
                const iframe = document.querySelector('iframe');
                if (!iframe) return;

                function sendTheme() {
                    const theme = document.documentElement.dataset.theme || 'dark';
                    iframe.contentWindow.postMessage(
                        { type: 'theme', payload: { theme: theme } },
                        'http://localhost:3001'
                    );
                }

                function sendLanguage() {
                    const lang = document.documentElement.getAttribute('lang') || 'en';
                    iframe.contentWindow.postMessage(
                        { type: 'language', payload: { lang: lang } },
                        'http://localhost:3001'
                    );
                }

                iframe.onload = function() {
                    sendTheme();
                    sendLanguage();
                };

                // Listen for Observatory ready message
                window.addEventListener('message', function(event) {
                    if (event.origin !== 'http://localhost:3001') return;
                    if (event.data && event.data.type === 'ready') {
                        sendTheme();
                        sendLanguage();
                    }
                });

                // Watch for theme/language changes via MutationObserver
                var observer = new MutationObserver(function(mutations) {
                    mutations.forEach(function(m) {
                        if (m.attributeName === 'data-theme') sendTheme();
                        if (m.attributeName === 'lang') sendLanguage();
                        if (m.attributeName === 'dir') sendLanguage();
                    });
                });
                observer.observe(document.documentElement, { attributes: true });
            })();
        """),
        width="100%",
        height="calc(100vh - 56px)",
    )
