"""
Layout Engine - IDA-style split windows
"""
from rich.layout import Layout
from rich.panel import Panel
from .theme import style


class LayoutEngine:
    """Manages IDA-style window layout"""

    def __init__(self):
        self.layout = None
        self.panels = {}

    def create_default(self):
        """Default IDA-style layout:
        ┌─────────────────────────────────────┐
        │           HEADER                    │
        ├──────┬──────────────┬───────────────┤
        │      │              │               │
        │ NAV  │   DISASM     │   HEX         │
        │      │              │               │
        ├──────┴──────────────┴───────────────┤
        │           OUTPUT / LOG              │
        ├─────────────────────────────────────┤
        │           STATUS BAR                │
        └─────────────────────────────────────┘
        """
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="main", ratio=1),
            Layout(name="output", size=10),
            Layout(name="status", size=3),
        )
        layout["main"].split_row(
            Layout(name="nav", ratio=1),
            Layout(name="center", ratio=2),
            Layout(name="right", ratio=1),
        )
        layout["center"].split_column(
            Layout(name="disasm", ratio=2),
            Layout(name="hex", ratio=1),
        )
        self.layout = layout
        return layout

    def update_panel(self, name, content):
        """Update a panel"""
        if self.layout and name in self.layout:
            self.layout[name].update(content)

    def get(self):
        return self.layout
