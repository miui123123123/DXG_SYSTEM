"""
Hotkeys Manager - Global shortcuts system
"""

HOTKEYS = {
    # Navigation
    "F1":  "help",
    "F2":  "rename",
    "F3":  "search_next",
    "F5":  "decompile",
    "F7":  "run_script",
    "F9":  "set_breakpoint",
    "F10": "step_over",
    "F11": "step_into",
    "F12": "pause",

    # Views
    "Ctrl+H":  "hex_view",
    "Ctrl+D":  "disasm_view",
    "Ctrl+G":  "graph_view",
    "Ctrl+P":  "pcode_view",
    "Ctrl+L":  "hlil_view",
    "Ctrl+S":  "save",
    "Ctrl+E":  "export",
    "Ctrl+F":  "search",
    "Ctrl+N":  "new_scan",
    "Ctrl+R":  "reset",

    # Actions
    "Ctrl+B":  "toggle_breakpoints",
    "Ctrl+T":  "tree_view",
    "Ctrl+M":  "memory_map",
    "Ctrl+A":  "api_monitor",
    "Ctrl+C":  "quit",
}


class HotkeyManager:
    def __init__(self):
        self.bindings = dict(HOTKEYS)
        self.handlers = {}
        self.history = []

    def bind(self, key, handler, description=""):
        """Bind a key to a handler function"""
        self.bindings[key] = description or key
        self.handlers[key] = handler

    def trigger(self, key, *args, **kwargs):
        """Trigger a hotkey"""
        if key in self.handlers:
            self.history.append(key)
            try:
                return self.handlers[key](*args, **kwargs)
            except Exception as e:
                return {"error": str(e)}
        return {"error": f"no handler for {key}"}

    def list_all(self):
        """List all hotkeys"""
        return dict(self.bindings)

    def show_help(self):
        """Show help table"""
        from rich.table import Table
        from rich.console import Console
        from ui.theme import style

        t = Table(title="Hotkeys", box=None)
        t.add_column("Key", style=style("accent"), width=12)
        t.add_column("Action", style=style("fg"))
        for k, v in sorted(self.bindings.items()):
            t.add_row(k, v)
        Console().print(t)
