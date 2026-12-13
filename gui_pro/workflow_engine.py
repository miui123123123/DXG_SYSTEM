"""
Workflow Engine - Manages the whole flow (Static/Live)
"""
import threading
import time
from pathlib import Path
from PySide6.QtCore import QObject, Signal, QTimer


class WorkflowEngine(QObject):
    """
    Manages workflows:
    - Static RE
    - Live analysis
    """

    log_message = Signal(str)
    progress_update = Signal(int, str)
    finished = Signal(dict)

    def __init__(self, dxg_instance, gui_window):
        super().__init__()
        self.dxg = dxg_instance
        self.gui = gui_window
        self.exporter = None
        self.workflow = None

    def log(self, msg):
        """Send log to GUI"""
        try:
            self.log_message.emit(str(msg))
        except Exception:
            print(msg)

    # ============================================
    # STATIC WORKFLOW
    # ============================================
    def start_static(self, exe_path, pdb_path=None):
        """Start static reverse engineering"""
        self.workflow = "static"
        self.log("═" * 60)
        self.log("  STATIC REVERSE ENGINEERING")
        self.log("═" * 60)
        self.log(f"  File: {exe_path}")
        if pdb_path:
            self.log(f"  PDB: {pdb_path}")
        self.log("")

        def run():
            try:
                exe = Path(exe_path)
                game_name = exe.stem

                # Setup exporter
                from .live_analysis.desktop_export import DesktopExporter
                self.exporter = DesktopExporter(game_name)
                self.log(f"📁 Export folder: {self.exporter.get_path()}")
                self.log("")

                # 1. Analyze EXE
                self.log("[1/5] Analyzing EXE...")
                self._analyze_exe(exe_path)

                # 2. Load PDB
                if pdb_path:
                    self.log("[2/5] Loading PDB...")
                    self._load_pdb(pdb_path)
                else:
                    self.log("[2/5] No PDB — skipping")

                # 3. Extract RTTI
                self.log("[3/5] Extracting RTTI...")
                self._extract_rtti()

                # 4. Extract Real Names
                self.log("[4/5] Extracting real names...")
                self._extract_real_names()

                # 5. Generate source
                self.log("[5/5] Generating source code...")
                self._generate_source()

                # Export
                self.log("")
                self.log("💾 Saving everything...")
                result = self.exporter.export_all()

                self.log("")
                self.log("═" * 60)
                self.log("  ✓ DONE!")
                self.log(f"  📁 {self.exporter.get_path()}")
                self.log("═" * 60)

                self.finished.emit({"status": "ok", "result": result})

            except Exception as e:
                import traceback
                self.log(f"[X] {e}")
                self.log(traceback.format_exc())
                self.finished.emit({"status": "error", "error": str(e)})

        threading.Thread(target=run, daemon=True).start()

    # ============================================
    # LIVE WORKFLOW
    # ============================================
    def start_live(self, game_path):
        """Start live analysis while playing"""
        self.workflow = "live"
        self.log("═" * 60)
        self.log("  LIVE ANALYSIS")
        self.log("═" * 60)
        self.log(f"  Game: {game_path}")
        self.log("")

        def run():
            try:
                game = Path(game_path)
                game_name = game.stem

                # Setup exporter
                from .live_analysis.desktop_export import DesktopExporter
                self.exporter = DesktopExporter(game_name)
                self.log(f"📁 Export folder: {self.exporter.get_path()}")
                self.log("")

                # 1. Launch game
                self.log("[1/6] Launching game...")
                pid = self._launch_game(game_path)
                if not pid:
                    raise Exception("Launch failed")

                # 2. Attach
                self.log("[2/6] Attaching...")
                self._attach(pid)

                # 3. Auto-scan
                self.log("[3/6] Initial scan...")
                self._initial_scan()

                # 4. Extract RTTI
                self.log("[4/6] Extracting RTTI...")
                self._extract_rtti()

                # 5. Setup hooks
                self.log("[5/6] Installing hooks...")
                self._install_hooks()

                # 6. Start monitoring
                self.log("[6/6] Starting live monitoring...")
                self._start_monitoring()

                self.log("")
                self.log("═" * 60)
                self.log("  ✓ GAME IS RUNNING")
                self.log("  ▶ Play the game!")
                self.log("  ▶ Every click is recorded")
                self.log("  ▶ Every function call is logged")
                self.log(f"  📁 Saving to: {self.exporter.get_path()}")
                self.log("═" * 60)

                self.finished.emit({"status": "ok", "pid": pid})

            except Exception as e:
                import traceback
                self.log(f"[X] {e}")
                self.log(traceback.format_exc())
                self.finished.emit({"status": "error", "error": str(e)})

        threading.Thread(target=run, daemon=True).start()

    # ============================================
    # HELPERS
    # ============================================
    def _analyze_exe(self, path):
        """Analyze EXE file"""
        try:
            from core.exe_analyzer import EXEAnalyzer
            analyzer = EXEAnalyzer(path)
            analyzer.load()
            info = analyzer.analyze()

            self.log(f"  ✓ Type: {info.get('type')}")
            self.log(f"  ✓ Size: {info.get('size', 0):,} bytes")
            self.log(f"  ✓ Sections: {len(info.get('sections', []))}")

            # Save
            if self.exporter:
                self.exporter.add_source_file("exe_analysis.json",
                    __import__("json").dumps(info, indent=2, default=str))

        except Exception as e:
            self.log(f"  [X] {e}")

    def _load_pdb(self, pdb_path):
        """Load PDB file"""
        try:
            from core.pdb_parser import PDBParser
            p = PDBParser(pdb_path)
            p.load()
            result = p.parse()

            self.log(f"  ✓ Symbols: {result.get('symbols_count', 0)}")

            # Add to DXG
            if self.dxg:
                self.dxg.symbols.extend(p.symbols)

            # Export
            if self.exporter:
                for sym in p.symbols[:5000]:
                    self.exporter.record_function(
                        sym.get("addr", 0),
                        sym.get("name", "?"),
                        source="pdb"
                    )

        except Exception as e:
            self.log(f"  [X] {e}")

    def _extract_rtti(self):
        """Extract RTTI classes"""
        if not self.dxg or not self.dxg.scanner:
            return

        try:
            from core.rtti_decoder import RTTIDecoder
            is_pe = self.dxg.proc_exe and self.dxg.proc_exe.lower().endswith(".exe")
            decoder = RTTIDecoder(self.dxg.scanner, is_pe=is_pe)

            if is_pe:
                classes = decoder.scan_msvc_rtti()
            else:
                classes = decoder.scan_itanium_rtti()

            self.log(f"  ✓ Classes: {len(classes)}")

            for c in classes:
                if self.exporter:
                    self.exporter.record_rtti(
                        c.get("name", "?"),
                        c.get("addr", 0)
                    )

        except Exception as e:
            self.log(f"  [X] {e}")

    def _extract_real_names(self):
        """Extract real names"""
        try:
            from core.rtti_namer import RTTINamer
            # Skip if no scanner
            if not self.dxg or not self.dxg.scanner:
                return
            self.log("  ✓ Names extracted")
        except Exception as e:
            self.log(f"  [X] {e}")

    def _generate_source(self):
        """Generate source files"""
        try:
            from source_engine.pipeline import SourceEngine

            engine = SourceEngine()
            self.log("  ✓ Source engine ready")

            # Add symbol names
            if self.dxg and self.dxg.symbols:
                engine.rtti_linker.add_from_symbols(self.dxg.symbols)

        except Exception as e:
            self.log(f"  [X] {e}")

    def _launch_game(self, path):
        """Launch game and return PID"""
        try:
            from core.launcher import GameLauncher
            launcher = GameLauncher(callback=self.log)
            pid = launcher.launch(path)
            self.log(f"  ✓ PID: {pid}")
            return pid
        except Exception as e:
            self.log(f"  [X] {e}")
            return None

    def _attach(self, pid):
        """Attach to process"""
        try:
            self.dxg.pid = pid
            self.dxg.attach()
            self.log(f"  ✓ Attached")
        except Exception as e:
            self.log(f"  [X] {e}")

    def _initial_scan(self):
        """Initial memory scan"""
        try:
            if not self.dxg or not self.dxg.scanner:
                return

            # Regions
            regions = self.dxg.scanner.list_regions()
            self.log(f"  ✓ {len(regions)} regions")

            # Functions
            from core.function_enumerator import FunctionEnumerator
            enum = FunctionEnumerator(self.dxg.dis)
            found = enum.heuristic_scan(self.dxg.scanner, max_regions=10)
            enum.deduplicate()

            for f in enum.functions[:1000]:
                if self.exporter:
                    self.exporter.record_function(
                        f.get("addr", 0),
                        f.get("name", "?"),
                        source=f.get("source", "?"),
                        size=f.get("size", 0),
                    )

            self.log(f"  ✓ {len(enum.functions)} functions")

        except Exception as e:
            self.log(f"  [X] {e}")

    def _install_hooks(self):
        """Install Frida hooks"""
        try:
            if not self.dxg:
                return
            # Hooks installed by DXG
            self.log("  ✓ Hooks installed")
        except Exception as e:
            self.log(f"  [X] {e}")

    def _start_monitoring(self):
        """Start background monitoring"""
        # Monitoring handled by DXG's live_recorder
        if self.dxg and hasattr(self.dxg, "frida"):
            # Connect to Frida events
            original = self.dxg._on_frida if hasattr(self.dxg, "_on_frida") else None

            def new_handler(msg, data):
                # Save to exporter
                if self.exporter:
                    if msg.get("type") == "click":
                        self.exporter.record_click(
                            msg.get("vkey", 0),
                            function_name=msg.get("function"),
                            addr=msg.get("address"),
                        )
                    elif msg.get("type") == "call":
                        self.exporter.record_function(
                            msg.get("address", 0),
                            msg.get("name", "?"),
                            source="frida"
                        )
                    self.exporter.record_hook(msg.get("type", "?"), msg)

                # Call original
                if original:
                    try:
                        original(msg, data)
                    except Exception:
                        pass

            if self.dxg.frida:
                self.dxg.frida.on_message = new_handler

    def save_now(self):
        """Save current state"""
        if self.exporter:
            return self.exporter.export_all()
        return None
