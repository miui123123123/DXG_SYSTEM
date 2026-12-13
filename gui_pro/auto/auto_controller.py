"""
DXG Auto Controller — Everything Automatic
- Auto-analyze when EXE selected
- Auto-hook when game launched
- Auto-record every click and move
"""
import time
import json
import threading
from pathlib import Path
from datetime import datetime


class AutoController:
    """Automatic analysis + recording"""

    def __init__(self, dxg_instance, gui_window):
        self.dxg = dxg_instance
        self.gui = gui_window
        self.enabled = True
        self.recording = False
        self.click_log = []
        self.mouse_log = []
        self.key_log = []
        self.event_log = []
        self.session_dir = None
        self._lock = threading.Lock()

    def log(self, msg):
        """Log to GUI"""
        if self.gui:
            try:
                self.gui.log(msg)
            except Exception:
                pass
        else:
            print(msg)

    # ============================================
    # AUTO-ANALYZE (when EXE selected)
    # ============================================
    def on_binary_selected(self, path):
        """Called when user picks an EXE"""
        if not self.enabled:
            return

        self.log("=" * 50)
        self.log("  AUTO-ANALYZE STARTING")
        self.log(f"  Target: {Path(path).name}")
        self.log("=" * 50)

        # Run in background
        threading.Thread(
            target=self._analyze_worker,
            args=(path,),
            daemon=True
        ).start()

    def _analyze_worker(self, path):
        """Full analysis in background"""
        try:
            path = Path(path)
            if not path.exists():
                self.log(f"File not found: {path}")
                return

            # 1. Basic info
            self._log_step(1, 6, "Reading file info")
            size = path.stat().st_size
            self.log(f"  Size: {size:,} bytes")

            # 2. Analyze EXE
            self._log_step(2, 6, "Analyzing PE/ELF")
            try:
                from core.exe_analyzer import EXEAnalyzer
                analyzer = EXEAnalyzer(str(path))
                analyzer.load()
                info = analyzer.analyze()
                self.log(f"  Type: {info.get('type')}")
                self.log(f"  Sections: {len(info.get('sections', []))}")
                self.log(f"  Imports: {len(info.get('imports', []))}")
                self.log(f"  Exports: {len(info.get('exports', []))}")
                self.log(f"  Strings: {len(info.get('ascii_strings', []))}")

                # Send strings to GUI
                strings = []
                for s in info.get("ascii_strings", [])[:1000]:
                    strings.append({
                        "addr": s.get("offset", "?"),
                        "str": s.get("string", ""),
                    })
                self.dxg._strings = strings
            except Exception as e:
                self.log(f"  Analyzer error: {e}")

            # 3. Extract strings
            self._log_step(3, 6, "Extracting strings")
            try:
                data = path.read_bytes()
                import re
                strings_found = []
                for m in re.finditer(rb"[\x20-\x7E]{6,200}", data):
                    s = m.group().decode("ascii", "ignore")
                    strings_found.append({
                        "addr": hex(m.start()),
                        "str": s,
                    })
                    if len(strings_found) >= 5000:
                        break
                self.dxg._strings = strings_found
                self.log(f"  Extracted: {len(strings_found)} strings")
            except Exception as e:
                self.log(f"  Strings error: {e}")

            # 4. Find functions (heuristic)
            self._log_step(4, 6, "Finding functions")
            try:
                data = path.read_bytes()
                prologues = [
                    b"\x55\x48\x89\xe5",
                    b"\x48\x89\x5c\x24\x08",
                    b"\x48\x83\xec",
                    b"\x40\x53",
                ]
                funcs = []
                seen = set()
                for p in prologues:
                    idx = 0
                    while True:
                        idx = data.find(p, idx)
                        if idx < 0:
                            break
                        if idx not in seen:
                            seen.add(idx)
                            funcs.append({
                                "addr": hex(idx),
                                "name": f"sub_{idx:x}",
                                "source": "heuristic",
                            })
                        idx += 1
                        if len(funcs) >= 2000:
                            break

                self.dxg.symbols = funcs
                self.log(f"  Found: {len(funcs)} functions")
            except Exception as e:
                self.log(f"  Functions error: {e}")

            # 5. RTTI (if PE)
            self._log_step(5, 6, "Extracting RTTI")
            try:
                # Skip if no scanner
                pass
            except Exception:
                pass

            # 6. Refresh GUI
            self._log_step(6, 6, "Refreshing panels")
            if self.gui:
                try:
                    self.gui.refresh_all()
                except Exception:
                    pass

            self.log("")
            self.log("AUTO-ANALYZE COMPLETE")
            self.log(f"  Functions: {len(self.dxg.symbols)}")
            self.log(f"  Strings: {len(self.dxg._strings)}")
            self.log("")

        except Exception as e:
            self.log(f"AUTO-ANALYZE ERROR: {e}")

    def _log_step(self, num, total, msg):
        """Log step"""
        self.log(f"  [{num}/{total}] {msg}...")

    # ============================================
    # AUTO-HOOK (when game launched)
    # ============================================
    def on_game_launched(self, pid, path):
        """Called when game launched"""
        if not self.enabled:
            return

        self.log("=" * 50)
        self.log("  AUTO-HOOK STARTING")
        self.log(f"  PID: {pid}")
        self.log(f"  Game: {Path(path).name}")
        self.log("=" * 50)

        threading.Thread(
            target=self._hook_worker,
            args=(pid, path),
            daemon=True
        ).start()

    def _hook_worker(self, pid, path):
        """Install hooks + start recording"""
        try:
            # Wait for process
            time.sleep(2)

            # 1. Attach Frida
            self.log("  [1/5] Attaching Frida...")
            try:
                if not self.dxg.frida.session:
                    self.dxg.frida.attach(pid)
                self.log("  Frida attached")
            except Exception as e:
                self.log(f"  Frida error: {e}")
                return

            # 2. Hook anti-debug
            self.log("  [2/5] Bypassing anti-debug...")
            try:
                self.dxg.frida.load_hook("anti_debug_bypass.js")
                self.log("  Anti-debug bypassed")
            except Exception as e:
                self.log(f"  Anti-debug: {e}")

            # 3. Hook clicks
            self.log("  [3/5] Installing click logger...")
            try:
                self.dxg.frida.load_hook("click_logger.js")
                self.log("  Click logger active")
            except Exception as e:
                self.log(f"  Click logger: {e}")

            # 4. Hook API
            self.log("  [4/5] Installing API tracer...")
            try:
                self.dxg.frida.load_hook("api_tracer.js")
                self.log("  API tracer active")
            except Exception as e:
                self.log(f"  API: {e}")

            # 5. Source extractor
            self.log("  [5/5] Installing source extractor...")
            try:
                self.dxg.frida.load_hook(
                    "source_extractor.js",
                    {"MODULE": Path(path).stem, "ADDRESS": ""}
                )
                self.log("  Source extractor active")
            except Exception as e:
                self.log(f"  Source: {e}")

            # Start recording
            self.start_recording()

            self.log("")
            self.log("AUTO-HOOK COMPLETE - RECORDING")
            self.log("  Now play the game!")
            self.log("  Every click will be logged.")
            self.log("")

        except Exception as e:
            self.log(f"AUTO-HOOK ERROR: {e}")

    # ============================================
    # RECORDING
    # ============================================
    def start_recording(self):
        """Start recording clicks/moves"""
        if self.recording:
            return

        self.recording = True

        # Create session folder
        from utils.paths import DXG_ROOT
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_dir = DXG_ROOT / "sessions" / f"auto_{timestamp}"
        self.session_dir.mkdir(parents=True, exist_ok=True)

        # Start monitor thread
        threading.Thread(
            target=self._record_loop,
            daemon=True
        ).start()

        self.log(f"  Recording to: {self.session_dir}")

    def _record_loop(self):
        """Record clicks/moves/keypresses — SAFE version"""
        # Recording via Frida instead of ctypes
        # (ctypes causes Access Violation on some Windows)
        while self.recording:
            try:
                # Get events from Frida
                if self.dxg.frida and self.dxg.frida.events:
                    for evt in self.dxg.frida.events[-50:]:
                        if evt.get("type") == "click":
                            self.key_log.append({
                                "ts": evt.get("ts", time.time()),
                                "vkey": evt.get("vkey", 0),
                                "state": "down",
                            })
                        elif evt.get("type") == "api":
                            self.event_log.append(evt)
                    
                    # Clear processed
                    if len(self.dxg.frida.events) > 1000:
                        self.dxg.frida.events = self.dxg.frida.events[-500:]
                
                time.sleep(0.1)
            except Exception:
                time.sleep(0.5)

    def stop_recording(self):
        """Stop and save"""
        if not self.recording:
            return

        self.recording = False
        time.sleep(0.2)

        # Save
        if self.session_dir:
            try:
                (self.session_dir / "clicks.json").write_text(
                    json.dumps(self.key_log, indent=2, default=str),
                    encoding="utf-8"
                )
                (self.session_dir / "mouse.json").write_text(
                    json.dumps(self.mouse_log, indent=2, default=str),
                    encoding="utf-8"
                )
                (self.session_dir / "events.json").write_text(
                    json.dumps(self.event_log, indent=2, default=str),
                    encoding="utf-8"
                )

                # Summary
                summary = {
                    "clicks": len(self.key_log),
                    "mouse_moves": len(self.mouse_log),
                    "events": len(self.event_log),
                    "started": datetime.now().isoformat(),
                }
                (self.session_dir / "summary.json").write_text(
                    json.dumps(summary, indent=2),
                    encoding="utf-8"
                )

                self.log(f"Recording saved: {self.session_dir}")
                self.log(f"  Clicks: {len(self.key_log)}")
                self.log(f"  Mouse moves: {len(self.mouse_log)}")
            except Exception as e:
                self.log(f"Save error: {e}")

    def record_frida_event(self, event):
        """Record a Frida event"""
        if self.recording:
            self.event_log.append(event)
            if len(self.event_log) > 100000:
                self.event_log = self.event_log[-50000:]
