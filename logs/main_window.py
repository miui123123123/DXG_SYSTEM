"""
DXG Pro Main Window - Complete IDA Pro Style
"""
import sys
import os
import threading
from pathlib import Path

from PySide6.QtWidgets import (
    QMainWindow, QDockWidget, QWidget, QVBoxLayout, QHBoxLayout,
    QApplication, QMessageBox, QFileDialog, QInputDialog, QTabWidget,
    QSplitter, QLabel, QSizePolicy
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QAction, QKeySequence, QShortcut

from .theme import get_stylesheet, Colors
from .menu_bar import DXGMenuBar
from .toolbar import DXGToolBar
from .status_bar import DXGStatusBar
from .command_bar import DXGCommandBar
from .panels.functions_panel import FunctionsPanel
from .panels.disasm_panel import DisasmPanel
from .panels.hex_panel import HexPanel
from .panels.strings_panel import StringsPanel
from .panels.decompiled_panel import DecompiledPanel
from .panels.output_panel import OutputPanel
from .panels.navigation_bar import NavigationBar
from .panels.script_panel import ScriptPanel
from .settings_dialog import SettingsDialog
from .plugins_dialog import PluginsDialog
from .import_dialog import ImportDialog


class DXGMainWindow(QMainWindow):
    """Main window - Full IDA Pro style"""

    def __init__(self, dxg_instance, session=None):
        super().__init__()
        self.dxg = dxg_instance
        self.session = session

        self.setWindowTitle("GameReaper DXG v21 — IDA Pro Style")
        self.resize(1700, 1000)
        self.setDockNestingEnabled(True)

        # Apply theme
        self.setStyleSheet(get_stylesheet())

        # State
        self.current_addr = 0
        self.history = []
        self.history_pos = -1

        # Attach to DXG for scripts
        self.dxg._gui_window = self

        # Build
        self._build_ui()

        # Load
        QTimer.singleShot(500, self._initial_load)

    # ============================================
    # BUILD UI
    # ============================================
    def _build_ui(self):
        # Menu bar
        self.menubar = DXGMenuBar(self)
        self.setMenuBar(self.menubar)

        # Toolbar
        self.toolbar = DXGToolBar(self)
        self.addToolBar(self.toolbar)

        # Navigation bar (as a permanent toolbar-like widget)
        nav_container = QWidget()
        nav_container.setStyleSheet(
            "background-color: #252526; border-bottom: 1px solid #3e3e42;"
        )
        nav_layout = QVBoxLayout(nav_container)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(0)

        self.nav_bar = NavigationBar(self)
        self.nav_bar.address_entered.connect(self._on_address_entered)
        self.nav_bar.back_clicked.connect(self.on_nav_back)
        self.nav_bar.forward_clicked.connect(self.on_nav_forward)

        nav_layout.addWidget(self.nav_bar)

        self.addToolBarBreak()
        self._nav_toolbar = self.addToolBar("Navigation")
        self._nav_toolbar.setMovable(False)
        self._nav_toolbar.addWidget(nav_container)
        self._nav_toolbar.setFixedHeight(40)

        # Panels
        self.functions_panel = FunctionsPanel(self)
        self.disasm_panel = DisasmPanel(self)
        self.hex_panel = HexPanel(self)
        self.strings_panel = StringsPanel(self)
        self.decompiled_panel = DecompiledPanel(self)
        self.output_panel = OutputPanel(self)
        self.script_panel = ScriptPanel(self)

        # Connect
        self.functions_panel.function_clicked.connect(self.on_function_click)
        self.functions_panel.function_double_clicked.connect(self.on_function_dclick)
        self.strings_panel.string_clicked.connect(self.on_string_click)

        # Docks
        self._create_docks()

        # Command bar
        self.command_bar = DXGCommandBar(self)
        self.command_bar.setFixedHeight(32)
        self.command_bar.command_entered.connect(self.on_command)

        # Status bar
        self.status_bar = DXGStatusBar(self)
        self.setStatusBar(self.status_bar)

        # Add command bar to bottom
        cmd_dock = QDockWidget("Command", self)
        cmd_dock.setWidget(self.command_bar)
        cmd_dock.setTitleBarWidget(QWidget())
        cmd_dock.setFeatures(QDockWidget.NoDockWidgetFeatures)
        self.addDockWidget(Qt.BottomDockWidgetArea, cmd_dock)

        # Shortcuts
        self._setup_shortcuts()

    def _create_docks(self):
        # Functions
        self.func_dock = QDockWidget("📋 Functions", self)
        self.func_dock.setWidget(self.functions_panel)
        self.addDockWidget(Qt.LeftDockWidgetArea, self.func_dock)

        # Disasm
        self.disasm_dock = QDockWidget("💻 Disassembly", self)
        self.disasm_dock.setWidget(self.disasm_panel)
        self.addDockWidget(Qt.TopDockWidgetArea, self.disasm_dock)

        # Hex
        self.hex_dock = QDockWidget("🔢 Hex View", self)
        self.hex_dock.setWidget(self.hex_panel)
        self.addDockWidget(Qt.RightDockWidgetArea, self.hex_dock)

        # Decompiled
        self.decomp_dock = QDockWidget("📖 Decompiled", self)
        self.decomp_dock.setWidget(self.decompiled_panel)
        self.addDockWidget(Qt.RightDockWidgetArea, self.decomp_dock)
        self.tabifyDockWidget(self.hex_dock, self.decomp_dock)
        self.hex_dock.raise_()

        # Strings
        self.strings_dock = QDockWidget("📝 Strings", self)
        self.strings_dock.setWidget(self.strings_panel)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.strings_dock)

        # Output
        self.output_dock = QDockWidget("📜 Output", self)
        self.output_dock.setWidget(self.output_panel)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.output_dock)
        self.tabifyDockWidget(self.strings_dock, self.output_dock)
        self.strings_dock.raise_()

        # Script dock (right, tabbed with decompiled)
        self.script_dock = QDockWidget("📝 Scripts", self)
        self.script_dock.setWidget(self.script_panel)
        self.addDockWidget(Qt.RightDockWidgetArea, self.script_dock)
        self.tabifyDockWidget(self.decomp_dock, self.script_dock)

        QTimer.singleShot(100, self._resize_docks)

    def _resize_docks(self):
        self.resizeDocks(
            [self.func_dock, self.hex_dock, self.decomp_dock],
            [280, 400, 400], Qt.Horizontal
        )
        self.resizeDocks(
            [self.strings_dock, self.output_dock],
            [180, 180], Qt.Vertical
        )

    def _setup_shortcuts(self):
        shortcuts = {
            "Ctrl+O": self.on_open,
            "Ctrl+L": self.on_launch_game,
            "Ctrl+P": self.on_pick_process,
            "Ctrl+S": self.on_save,
            "Ctrl+1": lambda: self.show_panel("functions"),
            "Ctrl+2": lambda: self.show_panel("disasm"),
            "Ctrl+3": lambda: self.show_panel("hex"),
            "Ctrl+4": lambda: self.show_panel("strings"),
            "Ctrl+6": lambda: self.show_panel("decompiled"),
            "Ctrl+8": lambda: self.show_panel("output"),
            "F5": self.on_decompile,
            "F1": self.on_help,
            "G": self.on_jump_addr,
            "Ctrl+G": self.on_jump_func,
            "Ctrl+F": self.on_find,
            "Alt+Left": self.on_nav_back,
            "Alt+Right": self.on_nav_forward,
            "Escape": self._focus_command_bar,
        }

        for key, handler in shortcuts.items():
            sc = QShortcut(QKeySequence(key), self)
            sc.activated.connect(handler)

    # ============================================
    # INITIAL
    # ============================================
    def _initial_load(self):
        self.log("═" * 50)
        self.log("  GameReaper DXG v21 — Pro Edition")
        self.log("═" * 50)
        self.log("")
        self.log("▶ Workflow:")
        self.log("  1. 🎯 Attach   → Pick running process")
        self.log("  2. 🚀 Launch   → Start a game")
        self.log("  3. 📂 Open     → Load EXE")
        self.log("")
        self.log(f"▶ DXG commands: {len([m for m in dir(self.dxg) if m.startswith('cmd_')])}")
        self.log("")

        self.refresh_all()

    def refresh_all(self):
        """Refresh all panels"""
        try:
            syms = getattr(self.dxg, "symbols", []) or []
            self.functions_panel.load_functions(syms)
            self.nav_bar.load_functions(syms)

            strings = getattr(self.dxg, "_strings", []) or []
            self.strings_panel.load_strings(strings)

            self.log(f"✓ Loaded: {len(syms)} functions, {len(strings)} strings")

        except Exception as e:
            self.log(f"❌ Refresh: {e}")

    # ============================================
    # ACTIONS
    # ============================================
    def on_open(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open Executable", "",
            "Executables (*.exe *.dll);;All Files (*)"
        )
        if not path:
            return

        self.log(f"📂 Opened: {path}")
        self.dxg.proc_exe = path
        self.dxg.proc_name = Path(path).stem
        self.status_bar.set_status(f"Loaded: {Path(path).name}")

        QMessageBox.information(self, "Loaded",
            f"File: {Path(path).name}\n\n"
            f"Now click 🎯 Attach to pick a running process,\n"
            f"or 🚀 Launch to start this executable.")

    def on_open_pdb(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open PDB", "", "PDB Files (*.pdb);;All Files (*)"
        )
        if path:
            self.log(f"📄 PDB: {path}")
            try:
                from core.pdb_parser import PDBParser
                p = PDBParser(path)
                p.load()
                result = p.parse()
                self.log(f"✓ PDB loaded: {result.get('symbols_count', 0)} symbols")
                self.dxg.symbols.extend(p.symbols)
                self.refresh_all()
            except Exception as e:
                self.log(f"❌ PDB: {e}")

    def on_launch_game(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Launch Game", "", "Executables (*.exe);;All Files (*)"
        )
        if path:
            self._launch(path)

    def _launch(self, path):
        self.log(f"🚀 Launching: {path}")

        def worker():
            try:
                from core.launcher import GameLauncher
                launcher = GameLauncher(
                    callback=lambda m: QTimer.singleShot(0, lambda: self.log(m))
                )
                pid = launcher.launch(path)
                QTimer.singleShot(0, lambda: self._on_launched(pid, path))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"❌ Launch: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def _on_launched(self, pid, path):
        self.dxg.pid = pid
        self.dxg.proc_exe = path
        self.dxg.proc_name = Path(path).stem

        self.log(f"✓ Launched: PID {pid}")
        self.status_bar.set_status(f"Running: {Path(path).name}")

        def attach_worker():
            try:
                self.dxg.attach()
                QTimer.singleShot(0, lambda: self.log("✓ Attached"))
                QTimer.singleShot(500, lambda: self.run_cmd("cmd_scan"))
                QTimer.singleShot(1500, lambda: self.run_cmd("cmd_rtti"))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"❌ Attach: {e}"))

        threading.Thread(target=attach_worker, daemon=True).start()

    def on_pick_process(self):
        try:
            import psutil
            procs = []
            for p in psutil.process_iter(["pid", "name"]):
                procs.append(f"{p.info['pid']} - {p.info['name']}")

            items = procs[:200]
            item, ok = QInputDialog.getItem(
                self, "Pick Process", "Select:", items, 0, False
            )

            if ok and item:
                pid = int(item.split(" - ")[0])
                name = item.split(" - ")[1]
                self._attach_to(pid, name)

        except Exception as e:
            self.log(f"❌ Pick: {e}")

    def _attach_to(self, pid, name):
        self.log(f"🎯 Attaching: {name} (PID {pid})...")

        def worker():
            try:
                self.dxg.pid = pid
                self.dxg.proc_name = name

                try:
                    import psutil
                    self.dxg.proc_exe = psutil.Process(pid).exe()
                except Exception:
                    pass

                self.dxg.attach()

                QTimer.singleShot(0, lambda: self.log(f"✓ Attached to {name}"))
                QTimer.singleShot(0, lambda: self.status_bar.set_status(f"Attached: {name}"))

                # Auto scan
                QTimer.singleShot(500, lambda: self.run_cmd("cmd_scan"))
                QTimer.singleShot(1500, lambda: self.run_cmd("cmd_rtti"))

            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"❌ Attach: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def on_save(self):
        try:
            self.dxg.cmd_export()
            self.log("✓ Saved")
        except Exception as e:
            self.log(f"❌ Save: {e}")

    def on_export(self): self.on_save()

    def on_open_output(self):
        from utils.paths import DXG_ROOT
        try:
            os.startfile(str(DXG_ROOT))
        except Exception:
            self.log(f"Output: {DXG_ROOT}")

    def on_rename(self): self.log("Rename: N")
    def on_comment(self): self.log("Comment: ;")
    def on_set_type(self): self.log("Type: Y")
    def on_copy(self): pass

    def on_copy_addr(self):
        QApplication.clipboard().setText(f"0x{self.current_addr:x}")
        self.log(f"Copied: 0x{self.current_addr:x}")

    def on_prefs(self):
        QMessageBox.information(self, "Preferences", "app/config/settings.json")

    # ============================================
    # NAVIGATION
    # ============================================
    def _on_address_entered(self, text):
        """Address entered in nav bar"""
        text = text.strip()

        # Try as hex
        try:
            if text.startswith("0x"):
                addr = int(text, 16)
            else:
                addr = int(text, 16)
            self.navigate_to(addr)
            return
        except ValueError:
            pass

        # Try as function name
        for s in getattr(self.dxg, "symbols", []):
            if text.lower() in str(s.get("name", "")).lower():
                try:
                    a = s.get("addr")
                    addr = int(a, 16) if isinstance(a, str) else a
                    self.navigate_to(addr)
                    return
                except (ValueError, TypeError):
                    pass

        self.log(f"❌ Not found: {text}")

    def on_jump_addr(self):
        addr_str, ok = QInputDialog.getText(self, "Jump", "Address (hex):")
        if ok and addr_str:
            try:
                addr = int(addr_str, 16)
                self.navigate_to(addr)
            except ValueError:
                self.log("Invalid")

    def on_jump_func(self):
        name, ok = QInputDialog.getText(self, "Jump", "Function:")
        if not ok or not name:
            return
        for s in getattr(self.dxg, "symbols", []):
            if name.lower() in str(s.get("name", "")).lower():
                try:
                    a = s.get("addr")
                    addr = int(a, 16) if isinstance(a, str) else a
                    self.navigate_to(addr)
                    return
                except (ValueError, TypeError):
                    pass
        self.log(f"Not found: {name}")

    def navigate_to(self, addr):
        """Jump to address"""
        if not self.dxg.scanner:
            self.log("⚠ No process — click 🎯 Attach first")
            return

        try:
            code = self.dxg.scanner.read(addr, 512)
            if not code:
                self.log(f"⚠ Cannot read 0x{addr:x}")
                return

            asm = self.dxg.dis.disasm(code, addr, 40)
            self.disasm_panel.set_disasm(asm, addr)
            self.hex_panel.set_bytes(code[:256], addr)

            self.current_addr = addr
            self.status_bar.set_status(f"0x{addr:x}")
            self.nav_bar.set_address(addr)

            self.history.append(addr)
            self.history_pos = len(self.history) - 1

        except Exception as e:
            self.log(f"❌ Navigate: {e}")

    def on_nav_back(self):
        if self.history_pos > 0:
            self.history_pos -= 1
            self.navigate_to(self.history[self.history_pos])

    def on_nav_forward(self):
        if self.history_pos < len(self.history) - 1:
            self.history_pos += 1
            self.navigate_to(self.history[self.history_pos])

    def on_find(self):
        text, ok = QInputDialog.getText(self, "Find", "Text:")
        if ok and text:
            self.log(f"Search: {text}")

    def on_find_next(self):
        self.log("Find next")

    def _focus_command_bar(self):
        self.command_bar.focus()

    # ============================================
    # DECOMPILE
    # ============================================
    def on_decompile(self):
        if not self.dxg.scanner:
            self.log("⚠ No process")
            return

        addr = self.current_addr
        if addr == 0:
            self.log("⚠ No address selected")
            return

        self.log(f"🔬 Decompiling 0x{addr:x}...")

        def worker():
            try:
                from source_engine.pipeline import SourceEngine
                engine = SourceEngine()

                if self.dxg.symbols:
                    engine.rtti_linker.add_from_symbols(self.dxg.symbols)

                code = self.dxg.scanner.read(addr, 2048)
                asm = self.dxg.dis.disasm(code, addr, 100)
                result = engine.process_function(asm, addr)

                def update():
                    header = (
                        f"// {result['name']}\n"
                        f"// Source: {result['name_source']} "
                        f"(confidence: {result['name_confidence']:.2f})\n"
                        f"// Address: 0x{addr:x}\n\n"
                    )
                    code_text = header + "\n".join(result["code"])
                    self.decompiled_panel.set_code(
                        code_text,
                        f"{result['name']} · {result['name_source']}"
                    )
                    self.decomp_dock.raise_()

                QTimer.singleShot(0, update)
                QTimer.singleShot(0, lambda: self.log(f"✓ Decompiled: {result['name']}"))

            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"❌ Decompile: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def on_detach_frida(self):
        try:
            self.dxg.frida.detach()
            self.log("✓ Frida detached")
        except Exception as e:
            self.log(f"❌ {e}")

    # ============================================
    # PANELS
    # ============================================
    def show_panel(self, name):
        mapping = {
            "functions": self.func_dock,
            "disasm": self.disasm_dock,
            "hex": self.hex_dock,
            "strings": self.strings_dock,
            "decompiled": self.decomp_dock,
            "output": self.output_dock,
            "scripts": self.script_dock,
        }
        dock = mapping.get(name)
        if dock:
            dock.show()
            dock.raise_()

    def reset_layout(self):
        for dock in [self.func_dock, self.disasm_dock, self.hex_dock,
                     self.strings_dock, self.decomp_dock, self.output_dock]:
            dock.show()
        self._resize_docks()

    def toggle_fullscreen(self):
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

    # ============================================
    # EVENTS
    # ============================================
    def on_function_click(self, info):
        try:
            addr = info.get("addr")
            addr = int(addr, 16) if isinstance(addr, str) else addr
            self.navigate_to(addr)
        except (ValueError, TypeError):
            pass

    def on_function_dclick(self, info):
        self.on_function_click(info)

    def on_string_click(self, info):
        try:
            addr = info.get("addr")
            addr = int(addr, 16) if isinstance(addr, str) else addr
            self.navigate_to(addr)
        except (ValueError, TypeError):
            pass

    # ============================================
    # COMMANDS
    # ============================================
    def on_command(self, cmd):
        cmd = cmd.strip()
        if not cmd:
            return

        self.log(f": {cmd}")

        parts = cmd.split()
        c = parts[0].lower()
        args = parts[1:]

        if c in ("help", "?"): self.on_help()
        elif c in ("q", "quit", "exit"): self.close()
        elif c == "goto" and args:
            try: self.navigate_to(int(args[0], 16))
            except ValueError: self.log("Invalid")
        elif c in ("cls", "clear"): self.output_panel.clear()
        else: self.run_cmd(f"cmd_{c}")

    def run_cmd(self, cmd_name):
        method = getattr(self.dxg, cmd_name, None)
        if not method:
            self.log(f"❌ Unknown: {cmd_name}")
            return

        self.log(f"▶ {cmd_name}")

        def worker():
            try:
                method()
                QTimer.singleShot(0, self.refresh_all)
                QTimer.singleShot(0, lambda: self.log(f"✓ {cmd_name}"))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"❌ {cmd_name}: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def log(self, msg):
        self.output_panel.log(str(msg))

    # ============================================
    # HELP
    # ============================================

    # ============================================
    # SETTINGS & PLUGINS
    # ============================================

    def on_import_extensions(self):
        """Open import extensions dialog"""
        dialog = ImportDialog(self)
        dialog.exec()

    def on_settings(self):
        """Open settings dialog"""
        dialog = SettingsDialog(self)
        dialog.exec()

    def on_plugins(self):
        """Open plugins manager"""
        dialog = PluginsDialog(self)
        dialog.exec()

    def on_reset_layout(self):
        """Reset layout"""
        self.reset_layout()

    def on_theme_changed(self, name):
        """Theme changed"""
        from .theme import get_stylesheet
        self.setStyleSheet(get_stylesheet())
        self.log(f"✓ Theme: {name}")

    def on_help(self):
        QMessageBox.information(self, "DXG Help", """
DXG Pro — Commands & Shortcuts

WORKFLOW:
  🎯 Attach → Pick running process
  🚀 Launch → Start a game
  📂 Open   → Load EXE file

NAVIGATION:
  G        Jump to address
  Ctrl+G   Jump to function
  Ctrl+F   Find
  Alt+←/→  Back/Forward
  Escape   Focus command bar

PANELS:
  Ctrl+1-8  Toggle panels
  F5        Decompile
  F1        Help
""")

    def on_shortcuts(self): self.on_help()

    def on_check_frida(self):
        try:
            import frida
            QMessageBox.information(self, "Frida", f"Frida {getattr(frida,'__version__','?')} ✓")
        except ImportError:
            QMessageBox.warning(self, "Frida", "Not installed")

    def on_sysinfo(self):
        import platform
        info = f"OS: {platform.system()}\n"
        info += f"Python: {sys.version.split()[0]}\n"
        info += f"Commands: {len([m for m in dir(self.dxg) if m.startswith('cmd_')])}"
        QMessageBox.information(self, "Info", info)

    def on_about(self):
        QMessageBox.information(self, "About", """
GameReaper DXG v21.0 — Pro Edition

IDA Pro-Style Reverse Engineering Suite
88 commands · 75+ tools · Free & Open

© 2026
""")


def launch_gui(dxg_instance, session=None):
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("GameReaper DXG")
    window = DXGMainWindow(dxg_instance, session)
    window.show()
    return app.exec()
