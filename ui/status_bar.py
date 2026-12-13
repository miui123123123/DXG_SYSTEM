"""
Status Bar - Live status display
"""
import time
from rich.text import Text
from rich.panel import Panel
from .theme import style


class StatusBar:
    def __init__(self):
        self.message = ""
        self.message_time = 0
        self.duration = 3

    def set_message(self, msg, duration=3):
        self.message = msg
        self.message_time = time.time()
        self.duration = duration

    def render(self, dxg, nav=None, extra=None):
        """Render the status bar"""
        parts = []

        # Target
        if getattr(dxg, "proc_name", None):
            parts.append(f"[{style('success')}]▶ {dxg.proc_name}[/]")
        else:
            parts.append(f"[{style('fg_dim')}]◌ No target[/]")

        # PID
        if getattr(dxg, "pid", None):
            parts.append(f"[{style('info')}]PID: {dxg.pid}[/]")

        # Current view
        if nav and nav.current():
            cur = nav.current()
            parts.append(f"[{style('accent')}]@{cur['addr'] if isinstance(cur['addr'], str) else hex(cur['addr'])}[/]")

        # Stats
        if getattr(dxg, "hook_events", None):
            parts.append(f"[{style('symbol')}]Hooks: {len(dxg.hook_events)}[/]")
        if getattr(dxg, "symbols", None):
            parts.append(f"[{style('primary')}]Sym: {len(dxg.symbols)}[/]")

        # Extra info
        if extra:
            parts.append(f"[{style('fg_dim')}]{extra}[/]")

        # Temporary message
        if self.message and time.time() - self.message_time < self.duration:
            parts.append(f"[{style('accent')} bold]{self.message}[/]")

        return Panel(
            " │ ".join(parts),
            border_style=style("border"),
            height=3,
        )
