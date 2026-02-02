"""Global application state -- language, theme, sidebar."""

import reflex as rx

from natrix.i18n.translations import t as _t


class AppState(rx.State):
    """Global app state shared across all pages."""

    # Language: "en" or "he"
    language: str = "en"

    # Theme: "light", "dark", or "system"
    theme_mode: str = "dark"

    # Sidebar collapsed state
    sidebar_collapsed: bool = False

    # Current active route (for sidebar highlighting)
    active_route: str = "/"

    @rx.var
    def is_rtl(self) -> bool:
        """Whether the current language is RTL."""
        return self.language == "he"

    @rx.var
    def dir(self) -> str:
        """HTML dir attribute value."""
        return "rtl" if self.language == "he" else "ltr"

    @rx.var
    def is_dark(self) -> bool:
        """Whether dark theme is active."""
        return self.theme_mode == "dark"

    def toggle_language(self) -> None:
        """Switch between English and Hebrew."""
        self.language = "he" if self.language == "en" else "en"

    def set_language(self, lang: str) -> None:
        """Set language explicitly."""
        if lang in ("en", "he"):
            self.language = lang

    def toggle_theme(self) -> None:
        """Switch between light and dark."""
        self.theme_mode = "light" if self.theme_mode == "dark" else "dark"

    def set_theme(self, mode: str) -> None:
        """Set theme explicitly."""
        if mode in ("light", "dark", "system"):
            self.theme_mode = mode

    def toggle_sidebar(self) -> None:
        """Collapse/expand the sidebar."""
        self.sidebar_collapsed = not self.sidebar_collapsed

    def t(self, key: str) -> str:
        """Translate a key using current language."""
        return _t(key, self.language)
