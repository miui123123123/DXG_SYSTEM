"""
Live Dashboard - Real-time stats with layout
"""
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.progress import Progress, BarColumn, TextColumn
import time
from .theme import style


class Dashboard:
    """Live updating dashboard"""

    def __init__(self):
        self.start_time = time.time()
        self.stats = {}
        self.live = None

    def update_stats(self, stats):
        self.stats = stats

    def _make_layout(self):
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="main", ratio=1),
            Layout(name="footer", size=3),
        )
        layout["main"].split_row(
            Layout(name="left", ratio=1),
            Layout(name="right", ratio=1),
        )
        return layout

    def _render_header(self):
        from .panels import make_header
        uptime = time.time() - self.start_time
        return make_header("DXG DASHBOARD",
                           f"Uptime: {uptime:.0f}s · Sessions: {self.stats.get('sessions', 0)}")

    def _render_stats_table(self):
        t = Table(box=None, show_header=False, padding=(0, 1))
        t.add_column("Key", style=style("fg_dim"), width=16)
        t.add_column("Value", style=style("primary"))

        rows = [
            ("Game", self.stats.get("game", "-")),
            ("PID", self.stats.get("pid", "-")),
            ("Regions", f"{self.stats.get('regions', 0):,}"),
            ("Symbols", f"{self.stats.get('symbols', 0):,}"),
            ("Functions", f"{self.stats.get('functions', 0):,}"),
            ("RTTI Classes", f"{self.stats.get('classes', 0):,}"),
            ("Vtables", f"{self.stats.get('vtables', 0):,}"),
            ("DLLs", f"{self.stats.get('dlls', 0):,}"),
            ("Hook Events", f"{self.stats.get('hooks', 0):,}"),
            ("Clicks", f"{self.stats.get('clicks', 0):,}"),
        ]
        for k, v in rows:
            t.add_row(k, str(v))
        return Panel(t, title=f"[{style('title')}]Statistics[/]",
                     border_style=style("border"))

    def _render_activity(self):
        from rich.console import Group
        recent = self.stats.get("recent_events", [])
        text = Text()
        for evt in recent[-15:]:
            ts = evt.get("ts", 0)
            evt_type = evt.get("type", "?")
            color = {
                "call": style("success"),
                "api": style("primary"),
                "crypto": style("danger"),
                "network": style("info"),
                "click": style("accent"),
            }.get(evt_type, style("fg"))
            text.append(f"[{ts:8.1f}s] ", style=style("fg_dim"))
            text.append(f"{evt_type:8} ", style=color)
            text.append(str(evt.get("name", ""))[:40] + "\n", style=style("fg"))
        if not recent:
            text.append("[dim]No activity yet[/dim]")
        return Panel(text, title=f"[{style('title')}]Live Activity[/]",
                     border_style=style("border"))

    def _render_footer(self):
        from .panels import make_status_bar
        return make_status_bar(self.stats)

    def render(self):
        layout = self._make_layout()
        layout["header"].update(self._render_header())
        layout["left"].update(self._render_stats_table())
        layout["right"].update(self._render_activity())
        layout["footer"].update(self._render_footer())
        return layout

    def start(self):
        """Start live display"""
        self.live = Live(self.render(), refresh_per_second=2, screen=True)
        self.live.start()

    def stop(self):
        if self.live:
            self.live.stop()
            self.live = None

    def refresh(self):
        if self.live:
            self.live.update(self.render())
