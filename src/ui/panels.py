"""
Panels - Reusable UI components
"""
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.box import ROUNDED, HEAVY, DOUBLE
from .theme import style


def make_header(title, subtitle=""):
    """Top header panel"""
    text = Text()
    text.append("═ " * 3, style=style("primary"))
    text.append(f" {title} ", style=style("title"))
    text.append("═ " * 3, style=style("primary"))
    if subtitle:
        text.append("\n")
        text.append(subtitle, style=style("comment"))
    return Panel(text, border_style=style("border_focus"), box=DOUBLE)


def make_status_bar(state):
    """Bottom status bar"""
    parts = []
    if state.get("game"):
        parts.append(f"[{style('success')}]▶ {state['game']}[/]")
    if state.get("pid"):
        parts.append(f"[{style('info')}]PID: {state['pid']}[/]")
    if state.get("hooks"):
        parts.append(f"[{style('symbol')}]Hooks: {state['hooks']}[/]")
    if state.get("regions"):
        parts.append(f"[{style('string')}]Regions: {state['regions']}[/]")
    if state.get("status"):
        parts.append(f"[{style('accent')}]{state['status']}[/]")
    return Panel(
        " │ ".join(parts) if parts else "[dim]Ready[/dim]",
        border_style=style("border"),
        box=ROUNDED,
    )


def make_functions_table(functions, limit=50):
    """Functions table"""
    t = Table(box=ROUNDED, border_style=style("border"), show_lines=False)
    t.add_column("#", style="dim", width=5)
    t.add_column("Address", style=style("addr"), width=16)
    t.add_column("Name", style=style("symbol"))
    t.add_column("Size", style=style("number"), width=10, justify="right")
    t.add_column("Source", style=style("info"), width=10)
    for i, f in enumerate(functions[:limit]):
        t.add_row(
            str(i),
            str(f.get("addr", "?")),
            str(f.get("name", "?"))[:60],
            str(f.get("size", 0)),
            str(f.get("source", "?"))[:10],
        )
    return t


def make_regions_table(regions, limit=30):
    """Memory regions table"""
    t = Table(box=ROUNDED, border_style=style("border"), show_lines=False)
    t.add_column("#", style="dim", width=4)
    t.add_column("Base", style=style("addr"), width=16)
    t.add_column("Size", style=style("number"), width=12, justify="right")
    t.add_column("Perms", style=style("info"), width=8)
    t.add_column("Path", style="white", overflow="fold")
    for i, r in enumerate(regions[:limit]):
        size_kb = r.get("size", 0) // 1024
        t.add_row(
            str(i),
            hex(r.get("start", 0)),
            f"{size_kb:,} KB",
            r.get("perms", "?"),
            r.get("path", "[anon]")[:50],
        )
    return t


def make_strings_table(strings, limit=50):
    """Strings table"""
    t = Table(box=ROUNDED, border_style=style("border"), show_lines=False)
    t.add_column("#", style="dim", width=4)
    t.add_column("Address", style=style("addr"), width=16)
    t.add_column("String", style=style("string"), overflow="fold")
    for i, s in enumerate(strings[:limit]):
        t.add_row(str(i), str(s.get("addr", "?")), str(s.get("str", "?"))[:80])
    return t


def make_dlls_table(dlls, limit=30):
    """DLLs table"""
    t = Table(box=ROUNDED, border_style=style("border"), show_lines=False)
    t.add_column("#", style="dim", width=4)
    t.add_column("DLL", style=style("symbol"))
    t.add_column("Size", style=style("number"), width=12, justify="right")
    t.add_column("Exports", style=style("info"), width=10, justify="right")
    t.add_column("Imports", style=style("info"), width=10, justify="right")
    for i, d in enumerate(dlls[:limit]):
        t.add_row(
            str(i),
            str(d.get("name", "?"))[:40],
            f"{d.get('size', 0):,}",
            str(d.get("exports", 0)),
            str(d.get("imports", 0)),
        )
    return t


def make_classes_table(classes, limit=30):
    """RTTI classes table"""
    t = Table(box=ROUNDED, border_style=style("border"), show_lines=False)
    t.add_column("#", style="dim", width=4)
    t.add_column("Address", style=style("addr"), width=16)
    t.add_column("Class Name", style=style("symbol"))
    t.add_column("Type", style=style("info"), width=15)
    for i, c in enumerate(classes[:limit]):
        t.add_row(
            str(i),
            str(c.get("addr", "?")),
            str(c.get("name", "?"))[:60],
            str(c.get("type", "?"))[:15],
        )
    return t
