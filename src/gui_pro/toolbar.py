"""
Toolbar - IDA Pro style with SVG icons
"""
from PySide6.QtWidgets import QToolBar, QToolButton, QSizePolicy
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon

try:
    from .icons_helper import load_icon
except ImportError:
    def load_icon(name, size=24):
        return QIcon()


class DXGToolBar(QToolBar):
    """IDA Pro-style toolbar"""

    def __init__(self, parent_window):
        super().__init__("Main", parent_window)
        self.window = parent_window

        self.setMovable(False)
        self.setIconSize(QSize(20, 20))
        self.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)

        self._build()

    def _add(self, icon_name, text, handler, tooltip=""):
        """Add toolbar button with icon"""
        btn = QToolButton()
        btn.setIcon(load_icon(icon_name, 20))
        btn.setText(text)
        btn.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        btn.setToolTip(tooltip or text)
        btn.clicked.connect(handler)
        self.addWidget(btn)
        return btn

    def _build(self):
        # ============ FILE ============
        self._add("folder", "Open", self.window.on_open, "Open executable")
        self._add("launch", "Launch", self.window.on_launch_game, "Launch game")
        self._add("attach", "Attach", self.window.on_pick_process, "Attach to process")
        self.addSeparator()

        # ============ ANALYSIS ============
        self._add("scan", "Scan", lambda: self.window.run_cmd("cmd_scan"), "AI Memory Scan")
        self._add("main", "Main", lambda: self.window.run_cmd("cmd_hunt_main"), "Hunt main function")
        self._add("rtti_tree", "RTTI", lambda: self.window.run_cmd("cmd_rtti"), "Extract RTTI")
        self.addSeparator()

        # ============ DECOMPILE ============
        self._add("decompile", "Decompile", self.window.on_decompile, "Decompile (F5)")
        self._add("hook", "Hook", lambda: self.window.run_cmd("cmd_frida_hook"), "Hook everything")
        self.addSeparator()

        # ============ NAVIGATION ============
        self._add("back", "Back", self.window.on_nav_back, "Go back (Alt+Left)")
        self._add("forward", "Forward", self.window.on_nav_forward, "Go forward (Alt+Right)")
        self._add("find", "Find", self.window.on_find, "Find (Ctrl+F)")
        self.addSeparator()

        # ============ TOOLS ============
        self._add("debugger", "Debugger", lambda: self.window.run_cmd("cmd_debugger"), "Built-in debugger")
        self._add("breakpoints", "Break", lambda: self.window.run_cmd("cmd_breakpoints"), "Breakpoints")
        self._add("quantum", "Quantum", lambda: self.window.run_cmd("cmd_quantum"), "Quantum Learning Graph")
        self.addSeparator()

        # ============ ULTIMATE v35 ============
        self._add("ai", "AI", self.window.on_ai_train, "Train AI Namer")
        self._add("activity", "Profile", self.window.on_profiler_report, "Profiler")
        self._add("save", "Record", self.window.on_session_toggle, "Session Record")
        self.addSeparator()

        # ============ SAVE ============
        self._add("save", "Save", self.window.on_save, "Save project (Ctrl+S)")

        # ============ SPACER ============
        spacer = QToolButton()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        spacer.setEnabled(False)
        self.addWidget(spacer)

        # ============ SETTINGS ============
        self._add("pcode", "Settings", self.window.on_settings, "Settings (Ctrl+,)")
        self._add("extensions", "Plugins", self.window.on_plugins, "Plugins (Ctrl+Shift+P)")

        # ============ RIGHT ============
        self._add("help", "Help", self.window.on_help, "Help (F1)")
