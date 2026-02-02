"""Global search state -- cross-module FTS5 search."""

import reflex as rx

from natrix.services.search import search, SearchResult


class SearchState(rx.State):
    """State for the global search overlay."""

    # Search overlay visibility
    search_open: bool = False
    search_query: str = ""
    search_results: list[dict] = []

    def open_search(self) -> None:
        """Open the search overlay."""
        self.search_open = True
        self.search_query = ""
        self.search_results = []

    def close_search(self) -> None:
        """Close the search overlay."""
        self.search_open = False
        self.search_query = ""
        self.search_results = []

    def set_search_query(self, value: str) -> None:
        """Update search query and run search."""
        self.search_query = value
        if len(value.strip()) < 2:
            self.search_results = []
            return
        results = search(value, limit=20)
        self.search_results = [
            {
                "module": r.module,
                "id": r.id,
                "title": r.title,
                "excerpt": r.excerpt[:120] + "..." if len(r.excerpt) > 120 else r.excerpt,
                "icon": _module_icon(r.module),
                "route": _module_route(r.module),
            }
            for r in results
        ]

    def navigate_to_result(self, module: str, record_id: str) -> None:
        """Navigate to a search result. Close search and redirect."""
        self.search_open = False
        self.search_query = ""
        self.search_results = []
        # Navigation is handled by the component via rx.redirect

    @rx.var
    def result_count(self) -> int:
        return len(self.search_results)

    @rx.var
    def has_results(self) -> bool:
        return len(self.search_results) > 0

    @rx.var
    def has_query(self) -> bool:
        return len(self.search_query.strip()) >= 2


def _module_icon(module: str) -> str:
    icons = {
        "skill": "zap",
        "project": "folder",
        "prompt": "message-square",
        "knowledge": "book-open",
    }
    return icons.get(module, "file")


def _module_route(module: str) -> str:
    routes = {
        "skill": "/skills",
        "project": "/projects",
        "prompt": "/prompts",
        "knowledge": "/knowledge",
    }
    return routes.get(module, "/")
