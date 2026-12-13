"""
Multi-Theme System - IDA Pro style + others
"""

THEMES = {
    "ida_dark": {
        "bg": "black",
        "bg_panel": "grey11",
        "bg_alt": "grey15",
        "fg": "grey85",
        "fg_dim": "grey50",
        "primary": "bright_cyan",
        "secondary": "bright_magenta",
        "accent": "bright_yellow",
        "success": "bright_green",
        "warning": "yellow",
        "danger": "bright_red",
        "info": "cyan",
        "title": "bright_cyan bold",
        "selected": "black on bright_cyan",
        "highlight": "bright_yellow",
        "addr": "bright_green",
        "symbol": "bright_yellow",
        "string": "bright_red",
        "comment": "grey50 italic",
        "keyword": "bright_magenta",
        "register": "bright_cyan",
        "number": "bright_blue",
        "border": "grey30",
        "border_focus": "bright_cyan",
    },

    "ida_light": {
        "bg": "white",
        "bg_panel": "grey93",
        "fg": "black",
        "fg_dim": "grey50",
        "primary": "blue",
        "secondary": "magenta",
        "accent": "red",
        "success": "green",
        "warning": "yellow",
        "danger": "red",
        "info": "blue",
        "title": "blue bold",
        "selected": "white on blue",
        "addr": "green",
        "symbol": "magenta",
        "string": "red",
        "keyword": "blue",
        "register": "cyan",
        "number": "green",
        "border": "grey50",
        "border_focus": "blue",
    },

    "matrix": {
        "bg": "black",
        "bg_panel": "grey7",
        "fg": "green",
        "fg_dim": "dark_green",
        "primary": "bright_green",
        "secondary": "green",
        "accent": "bright_green",
        "success": "bright_green",
        "warning": "yellow",
        "danger": "red",
        "info": "green",
        "title": "bright_green bold",
        "selected": "black on bright_green",
        "addr": "bright_green",
        "symbol": "green",
        "string": "green",
        "keyword": "bright_green",
        "register": "bright_green",
        "number": "green",
        "border": "dark_green",
        "border_focus": "bright_green",
    },

    "cyberpunk": {
        "bg": "black",
        "bg_panel": "grey11",
        "fg": "bright_white",
        "fg_dim": "grey50",
        "primary": "bright_magenta",
        "secondary": "bright_cyan",
        "accent": "bright_yellow",
        "success": "bright_green",
        "warning": "bright_yellow",
        "danger": "bright_red",
        "info": "bright_cyan",
        "title": "bright_magenta bold",
        "selected": "black on bright_magenta",
        "addr": "bright_yellow",
        "symbol": "bright_cyan",
        "string": "bright_red",
        "keyword": "bright_magenta",
        "register": "bright_cyan",
        "number": "bright_yellow",
        "border": "magenta",
        "border_focus": "bright_magenta",
    },
}

# Active theme
_active_theme = "ida_dark"


def set_theme(name):
    global _active_theme
    if name in THEMES:
        _active_theme = name
    return _active_theme


def get_theme():
    return THEMES.get(_active_theme, THEMES["ida_dark"])


def style(key):
    theme = get_theme()
    return theme.get(key, "white")


def list_themes():
    return list(THEMES.keys())


# ============================================================
# SPLASH
# ============================================================
SPLASH = r"""
[bold bright_cyan]
    ██████╗ ██╗  ██╗ ██████╗     ██╗   ██╗ ██╗ ██████╗ 
    ██╔══██╗╚██╗██╔╝██╔════╝     ██║   ██║███║██╔═████╗
    ██║  ██║ ╚███╔╝ ██║  ███╗    ██║   ██║╚██║██║██╔██║
    ██║  ██║ ██╔██╗ ██║   ██║    ╚██╗ ██╔╝ ██║████╔╝██║
    ██████╔╝██╔╝ ██╗╚██████╔╝     ╚████╔╝  ██║╚██████╔╝
    ╚═════╝ ╚═╝  ╚═╝ ╚═════╝       ╚═══╝   ╚═╝ ╚═════╝ 
[/bold bright_cyan]
[dim]          Reverse Engineering Suite · v10.0 · Ultimate Edition[/dim]
[dim]               "Every tool. Every feature. One program."[/dim]
"""
