"""
Context Menu - Right-click style options
"""
from rich.table import Table
from rich.prompt import Prompt
from .theme import style


class ContextMenu:
    def __init__(self, title="Options"):
        self.title = title
        self.items = []

    def add(self, key, label, handler=None):
        self.items.append({"key": key, "label": label, "handler": handler})

    def show(self, console):
        """Display and get selection"""
        t = Table(box=None, show_header=False, padding=(0, 2))
        t.add_column("k", style=style("accent"), width=4)
        t.add_column("l", style=style("fg"))
        for item in self.items:
            t.add_row(item["key"], item["label"])
        console.print(t)
        choice = Prompt.ask(f"[{style('primary')}]>>[/]", default="")

        for item in self.items:
            if item["key"] == choice:
                if item["handler"]:
                    return item["handler"]()
                return item["key"]
        return None
