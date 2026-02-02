"""Observability page -- Observatory micro-frontend via iframe with fallback."""

import reflex as rx

from natrix.state.app_state import AppState


def _t(en: str, he: str) -> rx.Component:
    return rx.cond(AppState.language == "he", he, en)


def _observatory_fallback() -> rx.Component:
    """Fallback message shown when Observatory is not running."""
    return rx.box(
        rx.vstack(
            rx.icon(
                tag="monitor-x",
                size=48,
                style={"color": "var(--text-muted)", "opacity": "0.5"},
            ),
            rx.heading(
                _t("Observatory Unavailable", "Observatory לא זמין"),
                size="5",
                weight="medium",
                style={"color": "var(--text-primary)"},
            ),
            rx.text(
                _t(
                    "The Observatory micro-frontend is not running on localhost:3001.",
                    "ה-Observatory micro-frontend לא רץ על localhost:3001.",
                ),
                style={"color": "var(--text-secondary)", "fontSize": "14px", "textAlign": "center"},
            ),
            rx.box(
                rx.vstack(
                    rx.text(
                        _t("To start Observatory:", "להפעלת Observatory:"),
                        style={"fontWeight": "600", "fontSize": "13px", "color": "var(--text-primary)"},
                    ),
                    rx.box(
                        rx.text(
                            "cd natrix/observatory && npm install && npm run dev",
                            style={
                                "fontFamily": "var(--font-mono)",
                                "fontSize": "12px",
                                "color": "var(--accent)",
                                "backgroundColor": "var(--bg-primary)",
                                "padding": "8px 12px",
                                "borderRadius": "6px",
                                "border": "1px solid var(--border-subtle)",
                            },
                        ),
                    ),
                    spacing="2",
                ),
                style={
                    "backgroundColor": "var(--bg-secondary)",
                    "border": "1px solid var(--border-subtle)",
                    "borderRadius": "8px",
                    "padding": "16px",
                    "marginTop": "8px",
                },
            ),
            rx.button(
                rx.icon(tag="refresh-cw", size=14),
                _t("Retry", "נסה שוב"),
                on_click=rx.call_script("window.location.reload()"),
                style={
                    "backgroundColor": "var(--accent)",
                    "color": "white",
                    "borderRadius": "6px",
                    "padding": "8px 16px",
                    "fontSize": "13px",
                    "fontWeight": "500",
                    "cursor": "pointer",
                    "border": "none",
                    "marginTop": "8px",
                    "_hover": {"opacity": "0.9"},
                },
            ),
            spacing="3",
            align="center",
            justify="center",
            padding="60px 20px",
        ),
        style={
            "display": "flex",
            "alignItems": "center",
            "justifyContent": "center",
            "width": "100%",
            "height": "calc(100vh - 56px)",
        },
        id="observatory-fallback",
    )


def observability_page() -> rx.Component:
    """Agent observability page -- Observatory micro-frontend via iframe."""
    return rx.box(
        # Observatory iframe
        rx.el.iframe(
            src="http://localhost:3001",
            width="100%",
            height="100%",
            id="observatory-iframe",
            style={
                "border": "none",
                "borderRadius": "8px",
            },
        ),
        # Fallback (hidden by default, shown via JS if iframe fails)
        _observatory_fallback(),
        # Script: postMessage bridge + iframe error detection
        rx.script("""
            (function() {
                var iframe = document.getElementById('observatory-iframe');
                var fallback = document.getElementById('observatory-fallback');
                if (!iframe || !fallback) return;

                // Initially hide fallback
                fallback.style.display = 'none';

                // Track if Observatory loaded successfully
                var loaded = false;

                function sendTheme() {
                    if (!loaded || !iframe.contentWindow) return;
                    var theme = document.documentElement.dataset.theme || 'dark';
                    iframe.contentWindow.postMessage(
                        { type: 'theme', payload: { theme: theme } },
                        'http://localhost:3001'
                    );
                }

                function sendLanguage() {
                    if (!loaded || !iframe.contentWindow) return;
                    var lang = document.documentElement.getAttribute('lang') || 'en';
                    iframe.contentWindow.postMessage(
                        { type: 'language', payload: { lang: lang } },
                        'http://localhost:3001'
                    );
                }

                iframe.onload = function() {
                    // Verify the iframe actually loaded content
                    try {
                        // If we get here without error, it loaded something
                        loaded = true;
                        iframe.style.display = 'block';
                        fallback.style.display = 'none';
                        sendTheme();
                        sendLanguage();
                    } catch(e) {
                        // Cross-origin errors are expected when it loads successfully
                        loaded = true;
                        iframe.style.display = 'block';
                        fallback.style.display = 'none';
                        sendTheme();
                        sendLanguage();
                    }
                };

                iframe.onerror = function() {
                    iframe.style.display = 'none';
                    fallback.style.display = 'flex';
                };

                // Listen for Observatory ready message
                window.addEventListener('message', function(event) {
                    if (event.origin !== 'http://localhost:3001') return;
                    if (event.data && event.data.type === 'ready') {
                        loaded = true;
                        iframe.style.display = 'block';
                        fallback.style.display = 'none';
                        sendTheme();
                        sendLanguage();
                    }
                });

                // Timeout: if not loaded after 5s, show fallback
                setTimeout(function() {
                    if (!loaded) {
                        iframe.style.display = 'none';
                        fallback.style.display = 'flex';
                    }
                }, 5000);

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
        style={"position": "relative"},
    )
