"""NatriX design system tokens and global styles."""

# -- Color Tokens --

LIGHT_COLORS = {
    "--bg-primary": "#fafafa",
    "--bg-secondary": "#f4f4f5",
    "--bg-tertiary": "#e4e4e7",
    "--border": "#d4d4d8",
    "--border-subtle": "#e4e4e7",
    "--text-primary": "#18181b",
    "--text-secondary": "#52525b",
    "--text-muted": "#a1a1aa",
    "--accent": "#3b82f6",
    "--accent-hover": "#2563eb",
    "--accent-subtle": "rgba(59, 130, 246, 0.1)",
    "--accent-subtle-border": "rgba(59, 130, 246, 0.3)",
    "--accent-text": "#ffffff",
    "--success": "#22c55e",
    "--success-subtle": "rgba(34, 197, 94, 0.1)",
    "--warning": "#f59e0b",
    "--warning-subtle": "rgba(245, 158, 11, 0.1)",
    "--error": "#ef4444",
    "--error-subtle": "rgba(239, 68, 68, 0.1)",
    "--info": "#6366f1",
    "--info-subtle": "rgba(99, 102, 241, 0.1)",
    "--shadow-color": "rgba(0, 0, 0, 0.05)",
    "--shadow-md": "0 2px 8px rgba(0, 0, 0, 0.08)",
    "--shadow-lg": "0 4px 16px rgba(0, 0, 0, 0.12)",
}

DARK_COLORS = {
    "--bg-primary": "#09090b",
    "--bg-secondary": "#18181b",
    "--bg-tertiary": "#27272a",
    "--border": "#3f3f46",
    "--border-subtle": "#27272a",
    "--text-primary": "#fafafa",
    "--text-secondary": "#a1a1aa",
    "--text-muted": "#71717a",
    "--accent": "#3b82f6",
    "--accent-hover": "#60a5fa",
    "--accent-subtle": "rgba(59, 130, 246, 0.15)",
    "--accent-subtle-border": "rgba(59, 130, 246, 0.4)",
    "--accent-text": "#ffffff",
    "--success": "#4ade80",
    "--success-subtle": "rgba(74, 222, 128, 0.15)",
    "--warning": "#fbbf24",
    "--warning-subtle": "rgba(251, 191, 36, 0.15)",
    "--error": "#f87171",
    "--error-subtle": "rgba(248, 113, 113, 0.15)",
    "--info": "#818cf8",
    "--info-subtle": "rgba(129, 140, 248, 0.15)",
    "--shadow-color": "rgba(0, 0, 0, 0.3)",
    "--shadow-md": "0 2px 8px rgba(0, 0, 0, 0.4)",
    "--shadow-lg": "0 4px 16px rgba(0, 0, 0, 0.5)",
}


# -- Typography --

FONT_SANS_EN = "'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif"
FONT_SANS_HE = "'Heebo', 'Inter', -apple-system, sans-serif"
FONT_MONO = "'JetBrains Mono', 'Cascadia Code', 'Fira Code', monospace"


# -- Spacing --

SPACE = {
    "0": "0px",
    "1": "4px",
    "2": "8px",
    "3": "12px",
    "4": "16px",
    "5": "20px",
    "6": "24px",
    "8": "32px",
    "10": "40px",
    "12": "48px",
}

# -- Radius --

RADIUS = {
    "sm": "4px",
    "md": "6px",
    "lg": "8px",
    "xl": "12px",
    "full": "9999px",
}

# -- Layout --

SIDEBAR_WIDTH = "240px"
SIDEBAR_COLLAPSED = "64px"
TOPBAR_HEIGHT = "56px"
CONTENT_MAX_WIDTH = "1200px"

# -- Transitions --

TRANSITION_FAST = "150ms ease-out"
TRANSITION_NORMAL = "200ms ease-out"
TRANSITION_SLOW = "300ms ease-out"


def _css_vars(colors: dict) -> str:
    """Convert a color dict to CSS variable declarations."""
    return "\n".join(f"  {k}: {v};" for k, v in colors.items())


GLOBAL_STYLES = f"""
@import url('https://fonts.googleapis.com/css2?family=Heebo:wght@300;400;500;600;700&family=Inter:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500&display=swap');

:root {{
{_css_vars(LIGHT_COLORS)}
  --font-sans: {FONT_SANS_EN};
  --font-mono: {FONT_MONO};
  --sidebar-width: {SIDEBAR_WIDTH};
  --topbar-height: {TOPBAR_HEIGHT};
}}

:root[data-theme="dark"],
.dark {{
{_css_vars(DARK_COLORS)}
}}

:root[dir="rtl"] {{
  --font-sans: {FONT_SANS_HE};
}}

* {{
  transition: background-color {TRANSITION_NORMAL},
              color {TRANSITION_NORMAL},
              border-color {TRANSITION_NORMAL},
              box-shadow {TRANSITION_NORMAL};
}}

body {{
  font-family: var(--font-sans);
  background-color: var(--bg-primary);
  color: var(--text-primary);
  font-size: 14px;
  line-height: 1.57;
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}}

code, pre {{
  font-family: var(--font-mono);
  font-size: 13px;
}}

::selection {{
  background-color: var(--accent-subtle);
  color: var(--text-primary);
}}

/* Scrollbar */
::-webkit-scrollbar {{
  width: 6px;
  height: 6px;
}}
::-webkit-scrollbar-track {{
  background: transparent;
}}
::-webkit-scrollbar-thumb {{
  background: var(--border);
  border-radius: 3px;
}}
::-webkit-scrollbar-thumb:hover {{
  background: var(--text-muted);
}}

/* Loading skeleton animation */
@keyframes skeleton-pulse {{
  0% {{ opacity: 0.4; }}
  50% {{ opacity: 0.8; }}
  100% {{ opacity: 0.4; }}
}}

.skeleton {{
  background: var(--bg-tertiary);
  border-radius: 4px;
  animation: skeleton-pulse 1.5s ease-in-out infinite;
}}

/* USB widget animations */
@keyframes pulse-green {{
  0%, 100% {{ box-shadow: 0 0 4px var(--success); }}
  50% {{ box-shadow: 0 0 12px var(--success); }}
}}

@keyframes pulse-red {{
  0%, 100% {{ box-shadow: 0 0 4px var(--error); }}
  50% {{ box-shadow: 0 0 12px var(--error); }}
}}

@keyframes gentle-shake {{
  0%, 100% {{ transform: translateX(0); }}
  25% {{ transform: translateX(-2px); }}
  75% {{ transform: translateX(2px); }}
}}

/* Responsive: tablet (< 1024px) */
@media (max-width: 1024px) {{
  :root {{
    --sidebar-width: 64px;
  }}
}}

/* Responsive: mobile (< 768px) */
@media (max-width: 768px) {{
  :root {{
    --sidebar-width: 0px;
    --topbar-height: 48px;
  }}
}}

/* Focus visible ring */
*:focus-visible {{
  outline: 2px solid var(--accent);
  outline-offset: 2px;
  border-radius: 4px;
}}
"""
