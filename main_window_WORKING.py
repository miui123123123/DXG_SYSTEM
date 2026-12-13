"""
DXG v25 Main Window — IDA Pro 9.4 Exact Layout
"""
import sys
import os
import threading
import json
from pathlib import Path

from PySide6.QtWidgets import (
    QMainWindow, QDockWidget, QWidget, QVBoxLayout, QHBoxLayout,
    QApplication, QMessageBox, QFileDialog, QInputDialog,
    QLabel, QSizePolicy, QSplitter
)
from PySide6.QtCore import Qt, QTimer, Signal, QSettings
from PySide6.QtGui import (
    QAction, QKeySequence, QShortcut, QIcon
)

from .theme import get_stylesheet, Colors
from .menu_bar import DXGMenuBar
from .toolbar import DXGToolBar
from .status_bar import DXGStatusBar
from .command_bar import DXGCommandBar
from .panels.navigation_bar import NavigationBar

from .panels.functions_panel import FunctionsPanel
from .panels.disasm_panel import DisasmPanel
from .panels.hex_panel import HexPanel
from .panels.strings_panel import StringsPanel
from .panels.decompiled_panel import DecompiledPanel
from .panels.output_panel import OutputPanel
from .panels.script_panel import ScriptPanel

# Ultimate features
try:
    from .ultimate.cache_engine import CACHE
    from .ultimate.fast_analyzer import FastAnalyzer
    # from .ultimate.code_editor import EmbeddedEditor  # DISABLED_BY_FIX
    from .ultimate.live_stats import LiveStats
    from .ultimate.ida_names_db import IDANamesDB, AutoNamer
    from .ultimate.anti_protection import AntiProtection
    from .ultimate.ai_namer import AINamer
    from .ultimate.session_replay import SessionReplay, PerformanceProfiler
    from .ultimate.asset_extractor import AssetExtractor, StringDecryptor
    # from .ultimate.key_extractor import KeyExtractor, SaveGameEditor, MemoryStreamer  # DISABLED_BY_FIX
    HAS_ULTIMATE = True
except ImportError as e:
    print(f"[!] Ultimate features: {e}")
    HAS_ULTIMATE = False

try:
    from .settings_dialog import SettingsDialog
except ImportError:
    SettingsDialog = None

try:
    from .plugins_dialog import PluginsDialog
except ImportError:
    PluginsDialog = None

try:
    from .import_dialog import ImportDialog
except ImportError:
    ImportDialog = None


# === Ultimate Features (v35) ===
try:
    from .ultimate.ai_namer import AINamer
    from .ultimate.session_replay import SessionReplay, PerformanceProfiler
    from .ultimate.asset_extractor import AssetExtractor, StringDecryptor
    # from .ultimate.key_extractor import KeyExtractor, SaveGameEditor, MemoryStreamer  # DISABLED_BY_FIX
    HAS_ULTIMATE_V35 = True
except ImportError as e:
    print(f"[!] Ultimate v35: {e}")
    HAS_ULTIMATE_V35 = False


class DXGMainWindow(QMainWindow):
    """
    IDA Pro 9.4-style main window

    Layout:
      Menu Bar
      Toolbar
      Navigation Bar
      ─┬──────────────┬───────────────────┬──────────────┐
       │              │                   │              │
       │  Functions   │  Disassembly      │  Decompiled  │
       │              │                   │              │
       │              ├───────────────────┴──────────────┤
       │              │  Strings | Hex | Symbols | ...   │
       └──────────────┴───────────────────────────────────┘
      Command Bar
      Status Bar
    """

    def __init__(self, dxg_instance, session=None):
        super().__init__()
        self.editor = None  # FIX
        self.dxg = dxg_instance
        self.session = session

        # Attach to DXG
        self.dxg._gui_window = self

        self.setWindowTitle("GameReaper DXG v25 — IDA Pro Style")
        self.resize(1700, 1000)
        self.setDockNestingEnabled(True)

        # Apply theme
        self.setStyleSheet(get_stylesheet())

        # State
        self.current_addr = 0
        self.history = []
        self.history_pos = -1

        # Settings for layout
        self.settings = QSettings("DXG", "Layout")

        # === Ultimate v35 instances ===
        if HAS_ULTIMATE_V35:
            self.ai_namer = AINamer()
            self.session_replay = SessionReplay()
            self.profiler = PerformanceProfiler()
            self.asset_extractor = AssetExtractor()
            self.string_decryptor = StringDecryptor()
            self.key_extractor = KeyExtractor()
            # self.save_editor = SaveGameEditor()  # DISABLED_BY_FIX
            self.memory_streamer = MemoryStreamer()
        else:
            self.ai_namer = None
            self.session_replay = None
            self.profiler = None
            self.asset_extractor = None
            self.string_decryptor = None
            self.key_extractor = None
            # self.save_editor = None  # DISABLED_BY_FIX
            self.memory_streamer = None

        # Build
        self.editor = None

        self._build_ui()
        self._restore_layout()

        # Load
        QTimer.singleShot(300, self._initial_load)

    # ============================================
    # BUILD UI
    # ============================================
    def _build_ui(self):
        # ============ MENU BAR ============
        self.menubar = DXGMenuBar(self)
        self.setMenuBar(self.menubar)

        # ============ TOOLBAR ============
        self.toolbar = DXGToolBar(self)
        self.addToolBar(self.toolbar)

        # ============ NAVIGATION BAR ============
        self._add_nav_bar()

        # ============ PANELS ============
        self.functions_panel = FunctionsPanel(self)
        self.disasm_panel = DisasmPanel(self)
        self.hex_panel = HexPanel(self)
        self.strings_panel = StringsPanel(self)
        self.decompiled_panel = DecompiledPanel(self)
        self.output_panel = OutputPanel(self)
        self.script_panel = ScriptPanel(self)

        # Connect signals
        self.functions_panel.function_clicked.connect(self.on_function_click)
        self.functions_panel.function_double_clicked.connect(self.on_function_dclick)
        self.strings_panel.string_clicked.connect(self.on_string_click)

        # ============ DOCK WIDGETS (IDA layout) ============
        self._create_docks()

        # ============ COMMAND BAR ============
        self.command_bar = DXGCommandBar(self)
        self.command_bar.setFixedHeight(32)
        self.command_bar.command_entered.connect(self.on_command)

        cmd_dock = QDockWidget("Command", self)
        cmd_dock.setWidget(self.command_bar)
        cmd_dock.setTitleBarWidget(QWidget())
        cmd_dock.setFeatures(QDockWidget.NoDockWidgetFeatures)
        self.addDockWidget(Qt.BottomDockWidgetArea, cmd_dock)

        # ============ STATUS BAR ============
        self.status_bar = DXGStatusBar(self)
        self.setStatusBar(self.status_bar)

        # ============ SHORTCUTS ============
        self._setup_shortcuts()

    def _add_nav_bar(self):
        """Add navigation bar as a top toolbar"""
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

    def _create_docks(self):
        """Create dock widgets in IDA layout"""
        # ============ FUNCTIONS (Left) ============
        self.func_dock = QDockWidget("📋 Functions", self)
        self.func_dock.setWidget(self.functions_panel)
        self.func_dock.setObjectName("functions_dock")
        self.func_dock.setAllowedAreas(Qt.AllDockWidgetAreas)
        self.addDockWidget(Qt.LeftDockWidgetArea, self.func_dock)

        # ============ DISASSEMBLY (Center-Top) ============
        self.disasm_dock = QDockWidget("💻 Disassembly", self)
        self.disasm_dock.setWidget(self.disasm_panel)
        self.disasm_dock.setObjectName("disasm_dock")
        self.disasm_dock.setAllowedAreas(Qt.AllDockWidgetAreas)
        self.addDockWidget(Qt.TopDockWidgetArea, self.disasm_dock)

        # ============ DECOMPILED (Center-Bottom) ============
        self.decomp_dock = QDockWidget("📖 Decompiled", self)
        self.decomp_dock.setWidget(self.decompiled_panel)
        self.decomp_dock.setObjectName("decomp_dock")
        self.decomp_dock.setAllowedAreas(Qt.AllDockWidgetAreas)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.decomp_dock)

        # ============ HEX (Right) ============
        self.hex_dock = QDockWidget("🔢 Hex View", self)
        self.hex_dock.setWidget(self.hex_panel)
        self.hex_dock.setObjectName("hex_dock")
        self.hex_dock.setAllowedAreas(Qt.AllDockWidgetAreas)
        self.addDockWidget(Qt.RightDockWidgetArea, self.hex_dock)

        # ============ STRINGS (Bottom) ============
        self.strings_dock = QDockWidget("📝 Strings", self)
        self.strings_dock.setWidget(self.strings_panel)
        self.strings_dock.setObjectName("strings_dock")
        self.strings_dock.setAllowedAreas(Qt.AllDockWidgetAreas)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.strings_dock)

        # ============ OUTPUT (Bottom - Tabbed) ============
        self.output_dock = QDockWidget("📜 Output", self)
        self.output_dock.setWidget(self.output_panel)
        self.output_dock.setObjectName("output_dock")
        self.output_dock.setAllowedAreas(Qt.AllDockWidgetAreas)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.output_dock)

        # ============ SCRIPTS (Bottom - Tabbed) ============
        self.script_dock = QDockWidget("📝 Scripts", self)
        self.script_dock.setWidget(self.script_panel)
        self.script_dock.setObjectName("script_dock")
        self.script_dock.setAllowedAreas(Qt.AllDockWidgetAreas)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.script_dock)

        # ============ TABIFY (like IDA) ============
        # Bottom: Strings + Output + Scripts
        self.tabifyDockWidget(self.strings_dock, self.output_dock)
        self.tabifyDockWidget(self.output_dock, self.script_dock)
        self.strings_dock.raise_()

        # Center: Disasm + Decompiled (they stack)
        # Right: Hex only

        # ============ SIZE ============
        # Embedded Editor dock (disabled)
        self.editor_dock = None
        QTimer.singleShot(100, self._resize_docks)

    def _resize_docks(self):
        """Set initial dock sizes"""
        try:
            # Left: Functions
            self.resizeDocks(
                [self.func_dock, self.disasm_dock, self.hex_dock],
                [280, 700, 350], Qt.Horizontal
            )
            # Vertical split (disasm vs decomp)
            self.resizeDocks(
                [self.disasm_dock, self.decomp_dock],
                [400, 250], Qt.Vertical
            )
        except Exception:
            pass

    def _setup_shortcuts(self):
        """Setup keyboard shortcuts (IDA-style)"""
        shortcuts = {
            "Ctrl+O": self.on_open,
            "Ctrl+L": self.on_launch_game,
            "Ctrl+P": self.on_pick_process,
            "Ctrl+S": self.on_save,
            "Ctrl+E": self.on_export,

            "Ctrl+1": lambda: self.show_panel("functions"),
            "Ctrl+2": lambda: self.show_panel("disasm"),
            "Ctrl+3": lambda: self.show_panel("hex"),
            "Ctrl+4": lambda: self.show_panel("strings"),
            "Ctrl+6": lambda: self.show_panel("decompiled"),
            "Ctrl+8": lambda: self.show_panel("output"),
            "Ctrl+9": lambda: self.show_panel("scripts"),

            "F5": self.on_decompile,
            "F1": self.on_help,
            "F2": self.on_rename,
            "G": self.on_jump_addr,
            "Ctrl+G": self.on_jump_func,
            "Ctrl+F": self.on_find,
            "Alt+Left": self.on_nav_back,
            "Alt+Right": self.on_nav_forward,
            "Escape": self._focus_command_bar,
            "Ctrl+,": self.on_settings,
            "Ctrl+Shift+P": self.on_plugins,
        }

        for key, handler in shortcuts.items():
            sc = QShortcut(QKeySequence(key), self)
            sc.activated.connect(handler)

    # ============================================
    # INITIAL LOAD
    # ============================================
    def _initial_load(self):
        self.log("═" * 60)
        self.log("  GameReaper DXG v25 — IDA Pro Style")
        self.log("═" * 60)
        self.log("")

        # Count commands
        cmd_count = len([m for m in dir(self.dxg) if m.startswith("cmd_")])
        self.log(f"✓ DXG commands: {cmd_count}")
        self.log("")

        self.log("▶ Workflow:")
        self.log("  🎯 Attach → Pick running process")
        self.log("  🚀 Launch → Start a game")
        self.log("  📂 Open   → Load EXE file")
        self.log("")

        self.log("▶ Shortcuts:")
        self.log("  Ctrl+1-9  Toggle panels")
        self.log("  F5        Decompile")
        self.log("  G         Jump to address")
        self.log("  Ctrl+F    Find")
        self.log("")

        self.refresh_all()

    def refresh_all(self):
        """Refresh all panels"""
        try:
            # Functions
            syms = getattr(self.dxg, "symbols", []) or []
            self.functions_panel.load_functions(syms)
            self.nav_bar.load_functions(syms)

            # Strings
            strings = getattr(self.dxg, "_strings", []) or []
            self.strings_panel.load_strings(strings)

            self.log(f"✓ {len(syms)} functions, {len(strings)} strings")
        except Exception as e:
            self.log(f"[X] Refresh: {e}")

    # ============================================
    # ACTIONS
    # ============================================
    def on_open(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open Executable", "",
            "Executables (*.exe *.dll *.sys);;All Files (*)"
        )
        if not path:
            return

        self.log(f"📂 Opened: {path}")
        self.dxg.proc_exe = path
        self.dxg.proc_name = Path(path).stem
        self.status_bar.set_status(f"Loaded: {Path(path).name}")

    def on_open_pdb(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open PDB", "", "PDB Files (*.pdb);;All Files (*)"
        )
        if not path:
            return

        self.log(f"📄 PDB: {path}")
        try:
            from core.pdb_parser import PDBParser
            p = PDBParser(path)
            p.load()
            result = p.parse()
            self.log(f"✓ PDB: {result.get('symbols_count', 0)} symbols")
            self.dxg.symbols.extend(p.symbols)
            self.refresh_all()
        except Exception as e:
            self.log(f"[X] {e}")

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
                QTimer.singleShot(0, lambda: self.log(f"[X] {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def _on_launched(self, pid, path):
        self.dxg.pid = pid
        self.dxg.proc_exe = path
        self.dxg.proc_name = Path(path).stem

        self.log(f"✓ Launched: PID {pid}")

        def attach_worker():
            try:
                self.dxg.attach()
                QTimer.singleShot(0, lambda: self.log("✓ Attached"))
                QTimer.singleShot(300, lambda: self.run_cmd("cmd_scan"))
                QTimer.singleShot(1000, lambda: self.run_cmd("cmd_rtti"))
                QTimer.singleShot(1500, lambda: self.run_cmd("cmd_extract_real_names"))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"[X] {e}"))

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
            self.log(f"[X] {e}")

    def _attach_to(self, pid, name):
        self.log(f"🎯 Attaching: {name} (PID {pid})")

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
                QTimer.singleShot(300, lambda: self.run_cmd("cmd_scan"))
                QTimer.singleShot(1000, lambda: self.run_cmd("cmd_rtti"))
                QTimer.singleShot(1500, lambda: self.run_cmd("cmd_extract_real_names"))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"[X] {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def on_save(self):
        try:
            self.dxg.cmd_export()
            self.log("✓ Saved")
            self._save_layout()
        except Exception as e:
            self.log(f"[X] {e}")

    def on_export(self):
        self.on_save()

    def on_open_output(self):
        from utils.paths import DXG_ROOT
        try:
            os.startfile(str(DXG_ROOT))
        except Exception:
            self.log(f"Output: {DXG_ROOT}")

    def on_rename(self):
        """Rename function at current address"""
        if not self.current_addr:
            self.log("⚠ No address selected")
            return

        new_name, ok = QInputDialog.getText(
            self, "Rename", f"New name for 0x{self.current_addr:x}:"
        )
        if ok and new_name:
            try:
                import idc
                idc.set_name(self.current_addr, new_name)
                self.log(f"✓ Renamed to {new_name}")
                self.refresh_all()
            except Exception as e:
                self.log(f"[X] {e}")

    def on_comment(self):
        self.log("Comment: right-click in disasm")

    def on_set_type(self):
        self.log("Set type: right-click")

    def on_copy(self):
        pass

    def on_copy_addr(self):
        QApplication.clipboard().setText(f"0x{self.current_addr:x}")
        self.log(f"Copied: 0x{self.current_addr:x}")

    def on_prefs(self):
        self.on_settings()

    def on_settings(self):
        """Open settings dialog"""
        if SettingsDialog:
            dialog = SettingsDialog(self)
            dialog.exec()
        else:
            self.log("[X] Settings not available")

    def on_plugins(self):
        """Open plugins manager"""
        if PluginsDialog:
            dialog = PluginsDialog(self)
            dialog.exec()
        else:
            self.log("[X] Plugins not available")

    def on_import_extensions(self):
        """Import from IDA/Ghidra"""
        if ImportDialog:
            dialog = ImportDialog(self)
            dialog.exec()
        else:
            self.log("[X] Import not available")

    def on_reset_layout(self):
        """Reset to default IDA layout"""
        try:
            self.func_dock.show()
            self.disasm_dock.show()
            self.decomp_dock.show()
            self.hex_dock.show()
            self.strings_dock.show()
            self.output_dock.show()
            self.script_dock.show()

            # Re-position
            self.addDockWidget(Qt.LeftDockWidgetArea, self.func_dock)
            self.addDockWidget(Qt.TopDockWidgetArea, self.disasm_dock)
            self.addDockWidget(Qt.BottomDockWidgetArea, self.decomp_dock)
            self.addDockWidget(Qt.RightDockWidgetArea, self.hex_dock)
            self.addDockWidget(Qt.BottomDockWidgetArea, self.strings_dock)
            self.addDockWidget(Qt.BottomDockWidgetArea, self.output_dock)
            self.addDockWidget(Qt.BottomDockWidgetArea, self.script_dock)

            self.tabifyDockWidget(self.strings_dock, self.output_dock)
            self.tabifyDockWidget(self.output_dock, self.script_dock)
            self.strings_dock.raise_()

            self._resize_docks()
            self.log("✓ Layout reset")
        except Exception as e:
            self.log(f"[X] {e}")

    # ============================================
    # LAYOUT PERSISTENCE
    # ============================================
    def _save_layout(self):
        """Save dock layout"""
        try:
            geometry = self.saveGeometry()
            state = self.saveState()
            self.settings.setValue("geometry", geometry)
            self.settings.setValue("state", state)
        except Exception:
            pass

    def _restore_layout(self):
        """Restore dock layout"""
        try:
            geometry = self.settings.value("geometry")
            state = self.settings.value("state")
            if geometry:
                self.restoreGeometry(geometry)
            if state:
                self.restoreState(state)
        except Exception:
            pass

    def closeEvent(self, event):
        """Save layout on close"""
        self._save_layout()
        # Export data
        try:
            if self.dxg.scanner:
                self.dxg.cmd_export()
        except Exception:
            pass
        event.accept()

    # ============================================
    # NAVIGATION
    # ============================================
    def _on_address_entered(self, text):
        """Address entered in nav bar"""
        text = text.strip()

        # Try hex
        try:
            if text.startswith("0x"):
                addr = int(text, 16)
            else:
                addr = int(text, 16)
            self.navigate_to(addr)
            return
        except ValueError:
            pass

        # Try function name
        for s in getattr(self.dxg, "symbols", []):
            if text.lower() in str(s.get("name", "")).lower():
                try:
                    a = s.get("addr")
                    addr = int(a, 16) if isinstance(a, str) else a
                    self.navigate_to(addr)
                    return
                except (ValueError, TypeError):
                    pass

        self.log(f"[X] Not found: {text}")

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
        """Navigate to address"""
        if not self.dxg.scanner:
            self.log("⚠ No process — attach first")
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
            self.log(f"[X] {e}")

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

    def _focus_command_bar(self):
        self.command_bar.focus()

    def toggle_fullscreen(self):
        self.showNormal() if self.isFullScreen() else self.showFullScreen()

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
        self.decompiled_panel.set_code("// Decompiling...\n", "")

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
                QTimer.singleShot(0, lambda: self.log(f"✓ {result['name']}"))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"[X] {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def on_detach_frida(self):
        try:
            self.dxg.frida.detach()
            self.log("✓ Frida detached")
        except Exception as e:
            self.log(f"[X] {e}")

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
        self.on_reset_layout()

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

        if c in ("help", "?"):
            self.on_help()
        elif c in ("q", "quit", "exit"):
            self.close()
        elif c == "goto" and args:
            try:
                self.navigate_to(int(args[0], 16))
            except ValueError:
                self.log("Invalid")
        elif c in ("cls", "clear"):
            self.output_panel.clear()
        else:
            self.run_cmd(f"cmd_{c}")

    def run_cmd(self, cmd_name):
        method = getattr(self.dxg, cmd_name, None)
        if not method:
            self.log(f"[X] Unknown: {cmd_name}")
            return

        self.log(f"▶ {cmd_name}")

        def worker():
            try:
                method()
                QTimer.singleShot(0, self.refresh_all)
                QTimer.singleShot(0, lambda: self.log(f"✓ {cmd_name}"))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"[X] {cmd_name}: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def log(self, msg):
        self.output_panel.log(str(msg))

    # ============================================
    # HELP
    # ============================================
    def on_help(self):
        QMessageBox.information(self, "DXG Help", """
DXG v25 — IDA Pro Style

WORKFLOW:
  🎯 Attach → Pick process
  🚀 Launch → Start game
  📂 Open → Load EXE

SHORTCUTS:
  Ctrl+1-9    Panels
  F5          Decompile
  F2          Rename
  G           Jump to address
  Ctrl+G      Jump to function
  Ctrl+F      Find
  Alt+←/→     Back/Forward
  Escape      Focus command bar
  Ctrl+,      Settings
  Ctrl+Shift+P Plugins

PANELS (drag to rearrange):
  📋 Functions    (left)
  💻 Disassembly  (center-top)
  📖 Decompiled   (center-bottom)
  🔢 Hex View     (right)
  📝 Strings      (bottom tab)
  📜 Output       (bottom tab)
  📝 Scripts      (bottom tab)

SCRIPTS:
  Bottom tab "Scripts"
  F5 to run
  Full IDA Pro 9.4 API
""")

    def on_shortcuts(self):
        self.on_help()

    def on_check_frida(self):
        try:
            import frida
            QMessageBox.information(self, "Frida",
                f"Frida {getattr(frida, '__version__', '?')} ✓")
        except ImportError:
            QMessageBox.warning(self, "Frida", "Not installed")

    def on_sysinfo(self):
        import platform
        info = f"OS: {platform.system()}\n"
        info += f"Python: {sys.version.split()[0]}\n"
        info += f"Commands: {len([m for m in dir(self.dxg) if m.startswith('cmd_')])}"
        QMessageBox.information(self, "System Info", info)

    # ============================================
    # ULTIMATE v35 METHODS
    # ============================================
    def on_ai_train(self):
        """Train AI namer on current symbols"""
        if not self.ai_namer:
            self.log("[X] AI Namer not available")
            return
        if not self.dxg.symbols or not self.dxg.scanner:
            self.log("[X] Need symbols + process")
            return

        funcs = []
        for s in self.dxg.symbols[:100]:
            try:
                addr = int(s.get("addr", "0x0"), 16) if isinstance(s.get("addr"), str) else s.get("addr")
                code = self.dxg.scanner.read(addr, 256)
                funcs.append({
                    "name": s.get("name", "?"),
                    "code": code,
                    "addr": addr,
                })
            except Exception:
                pass

        count = self.ai_namer.train_batch(funcs)
        self.log(f"✓ Trained on {count} functions")

    def on_ai_predict(self):
        """Predict names for unknown functions"""
        if not self.ai_namer:
            return
        if not self.dxg.scanner:
            return

        self.log("Predicting names...")
        results = []
        for s in self.dxg.symbols[:50]:
            try:
                addr = int(s.get("addr", "0x0"), 16) if isinstance(s.get("addr"), str) else s.get("addr")
                code = self.dxg.scanner.read(addr, 512)
                pred = self.ai_namer.predict(code, addr)
                if pred:
                    results.append((s.get("name", "?"), pred["name"], pred["confidence"]))
            except Exception:
                pass

        self.log(f"✓ {len(results)} predictions")
        for old, new, conf in results[:10]:
            self.log(f"  {old} → {new} ({conf:.2f})")

    def on_session_toggle(self):
        """Start/stop session recording"""
        if not self.session_replay:
            return
        if self.session_replay.recording:
            path = self.session_replay.stop()
            self.log(f"✓ Session saved: {path}")
        else:
            self.session_replay.start()
            self.log("▶ Session recording started")

    def on_profiler_report(self):
        """Show profiler report"""
        if not self.profiler:
            return
        report = self.profiler.report()
        self.log("=" * 40)
        self.log("PROFILER")
        self.log("=" * 40)
        self.log(f"Functions: {report['total_functions']}")
        self.log(f"Calls: {report['total_calls']}")
        for h in report["hottest"][:5]:
            self.log(f"  {h['name']}: {h['total']*1000:.2f}ms")

    def on_asset_extract(self):
        """Extract assets"""
        if not self.asset_extractor or not self.dxg.scanner:
            self.log("[X] Not available")
            return
        self.asset_extractor.scanner = self.dxg.scanner
        from utils.paths import DXG_ROOT
        out = DXG_ROOT / "assets"
        result = self.asset_extractor.extract_all_to(out, max_assets=50)
        self.log(f"✓ Found {result['total_found']}, saved {result['saved']}")
        self.log(f"→ {result['output_dir']}")

    def on_string_decrypt(self):
        """Auto-decrypt strings"""
        if not self.string_decryptor or not self.dxg.scanner:
            return
        self.log("Scanning for encrypted strings...")
        found = 0
        for r in self.dxg.scanner.list_regions(max_size=4*1024*1024)[:10]:
            data = self.dxg.scanner.read(r["start"], min(r["size"], 256*1024))
            if not data:
                continue
            for i in range(0, len(data) - 32, 64):
                chunk = data[i:i+32]
                ratio = sum(1 for b in chunk if 0x20 <= b < 0x7F) / len(chunk)
                if ratio < 0.3:
                    results = self.string_decryptor.try_xor_single(chunk)
                    if results and results[0]["confidence"] > 0.85:
                        found += 1
                        if found <= 5:
                            self.log(f"  0x{r['start']+i:x} key=0x{results[0]['key']:02x} → {results[0]['text'][:30]}")
        self.log(f"✓ {found} encrypted strings found")

    def on_key_extract(self):
        """Extract crypto keys"""
        if not self.key_extractor:
            return
        self.key_extractor.scanner = self.dxg.scanner
        if not self.dxg.scanner:
            return
        report = self.key_extractor.report()
        self.log(f"AES: {len(report['aes_keys'])}, Base64: {len(report['base64'])}")

    def on_save_editor_open(self):
        """Open save game editor"""
        if not self.save_editor:
            return
        from PySide6.QtWidgets import QFileDialog
        path, _ = QFileDialog.getOpenFileName(
            self, "Open Save", "",
            "Save Files (*.sav *.dat *.bin *.slot);;All (*.*)"
        )
        if not path:
            return
        result = self.save_editor.load(path)
        if "error" in result:
            self.log(f"[X] {result['error']}")
            return
        self.log(f"✓ Loaded: {result['size']} bytes")
        ints = self.save_editor.find_ints(0, 999999, limit=20)
        self.log(f"✓ {len(ints)} int candidates")

    def on_memory_stream(self):
        """Toggle memory streaming"""
        if not self.memory_streamer:
            return
        if self.memory_streamer.running:
            self.memory_streamer.stop()
            self.log("⏹ Streaming stopped")
        else:
            self.memory_streamer.scanner = self.dxg.scanner
            self.memory_streamer.start()
            self.log("▶ Streaming started")

    def on_about(self):
        QMessageBox.information(self, "About DXG", """
GameReaper DXG v32.0 PRO

IDA Pro-Style Reverse Engineering Suite

DEVELOPER:
  • miui
  • Discord: miui.1

FEATURES:
  • Full IDA Pro 9.4 API
  • Ghidra + RetDec decompilers
  • Frida live instrumentation
  • Python console
  • Function / XRefs / Call graphs
  • Source reconstruction engine
  • Quantum Learning Graph
  • 89+ commands
  • Full panel docking
  • Layout persistence
  • 80+ tools

LICENSE:
  • PRO Edition
  • Full access forever
  • No expiry
  • Yours permanently

SPECIAL THANKS:
  To every user who tries DXG.
  Your feedback makes it better.

© 2026 — miui
All rights reserved
""")


def launch_gui(dxg_instance, session=None):
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("GameReaper DXG")
    app.setApplicationVersion("25.0")

    window = DXGMainWindow(dxg_instance, session)
    window.show()

    return app.exec()
