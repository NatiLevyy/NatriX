"""NatriX i18n -- Lightweight translation system."""

import json
from pathlib import Path

_translations: dict[str, dict] = {}
_LOCALES_DIR = Path(__file__).parent / "locales"


def _load_translations() -> None:
    """Load all translation files from locales directory."""
    for lang_file in _LOCALES_DIR.glob("*.json"):
        lang = lang_file.stem
        with open(lang_file, "r", encoding="utf-8") as f:
            _translations[lang] = json.load(f)


def t(key: str, lang: str = "en") -> str:
    """Get translated string by dot-notation key.

    Example: t("nav.home", "he") -> "דף בית"
    """
    if not _translations:
        _load_translations()

    data = _translations.get(lang, _translations.get("en", {}))
    parts = key.split(".")
    current = data
    for part in parts:
        if isinstance(current, dict):
            current = current.get(part)
        else:
            return key
        if current is None:
            return key
    if isinstance(current, str):
        return current
    return key


def get_available_languages() -> list[str]:
    """Return list of available language codes."""
    if not _translations:
        _load_translations()
    return list(_translations.keys())
