"""Observability state -- agent sessions, events, and real-time polling."""

import asyncio
from datetime import datetime

import reflex as rx

from natrix.services import events as event_svc
from natrix.services import cleanup as cleanup_svc


class ObservabilityState(rx.State):
    """State for the agent observability page."""

    # View mode: "live" | "history" | "session_detail"
    view: str = "live"

    # Active session
    active_session: dict = {}

    # Live event feed (most recent first)
    live_events: list[dict] = []

    # Session history
    sessions: list[dict] = []

    # Selected session for detail view
    selected_session: dict = {}
    selected_events: list[dict] = []

    # Polling control
    _polling: bool = False
    last_event_count: int = 0

    # Expanded event IDs (for collapsible tool call details)
    expanded_events: list[str] = []

    def load_observability(self) -> None:
        """Initial load -- get active session and recent events."""
        self._load_active_session()
        self._load_recent_events()
        self._load_sessions()

    def _load_active_session(self) -> None:
        """Load the currently active session."""
        session = event_svc.get_active_session()
        self.active_session = session or {}

    def _load_recent_events(self) -> None:
        """Load recent events across all sessions."""
        self.live_events = event_svc.get_recent_events(limit=100)

    def _load_sessions(self) -> None:
        """Load session history."""
        self.sessions = event_svc.list_sessions(limit=50)

    def refresh_events(self) -> None:
        """Manual refresh of live events."""
        self._load_active_session()
        self._load_recent_events()
        self._load_sessions()

    def switch_to_live(self) -> None:
        """Switch to live view."""
        self.view = "live"
        self._load_active_session()
        self._load_recent_events()

    def switch_to_history(self) -> None:
        """Switch to session history view."""
        self.view = "history"
        self._load_sessions()

    def view_session(self, session_id: str) -> None:
        """View a specific session's details."""
        self.view = "session_detail"
        session = event_svc.get_session_by_id(session_id)
        self.selected_session = session or {}
        self.selected_events = event_svc.list_events(session_id, limit=200)

    def toggle_event(self, event_id: str) -> None:
        """Toggle expanded/collapsed state of an event."""
        if event_id in self.expanded_events:
            self.expanded_events = [e for e in self.expanded_events if e != event_id]
        else:
            self.expanded_events = self.expanded_events + [event_id]

    def go_back(self) -> None:
        """Navigate back from detail to history."""
        if self.view == "session_detail":
            self.view = "history"
            self._load_sessions()
        else:
            self.view = "live"

    @rx.var
    def active_session_id(self) -> str:
        return self.active_session.get("id", "")

    @rx.var
    def active_session_status(self) -> str:
        return self.active_session.get("status", "")

    @rx.var
    def active_event_count(self) -> int:
        return self.active_session.get("total_events", 0)

    @rx.var
    def has_active_session(self) -> bool:
        return bool(self.active_session.get("id"))

    @rx.var
    def live_event_count(self) -> int:
        return len(self.live_events)

    @rx.var
    def session_count(self) -> int:
        return len(self.sessions)

    # -- Data retention --

    retention_stats: dict = {}
    cleanup_result: dict = {}
    show_cleanup_dialog: bool = False

    def load_retention_stats(self) -> None:
        """Load retention statistics."""
        self.retention_stats = cleanup_svc.get_retention_stats()

    def open_cleanup_dialog(self) -> None:
        """Show the cleanup confirmation dialog."""
        self.load_retention_stats()
        self.show_cleanup_dialog = True

    def close_cleanup_dialog(self) -> None:
        """Close the cleanup dialog."""
        self.show_cleanup_dialog = False

    def execute_cleanup(self) -> None:
        """Run the cleanup and remove old events."""
        self.cleanup_result = cleanup_svc.cleanup_old_events()
        self.show_cleanup_dialog = False
        # Reload data
        self._load_sessions()
        self._load_recent_events()
        self.load_retention_stats()

    @rx.var
    def has_expiring_events(self) -> bool:
        return self.retention_stats.get("needs_cleanup", False)

    @rx.var
    def has_warning_events(self) -> bool:
        return self.retention_stats.get("warning_active", False)

    @rx.var
    def expiring_count(self) -> int:
        return self.retention_stats.get("expiring_events", 0)

    @rx.var
    def warning_count(self) -> int:
        return self.retention_stats.get("warning_events", 0)

    @rx.var
    def total_event_count(self) -> int:
        return self.retention_stats.get("total_events", 0)

    @rx.var
    def total_session_count_retention(self) -> int:
        return self.retention_stats.get("total_sessions", 0)

    @rx.var
    def cleanup_deleted_events(self) -> int:
        return self.cleanup_result.get("deleted_events", 0)

    @rx.var
    def cleanup_deleted_sessions(self) -> int:
        return self.cleanup_result.get("deleted_sessions", 0)
