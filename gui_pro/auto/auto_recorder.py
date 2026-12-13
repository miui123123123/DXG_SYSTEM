"""
DXG Auto Recorder — Desktop Export + Full Recording
- Every click → source file
- Every RTTI → linked to functions
- Every event → saved to Desktop
- Everything in ONE folder (DXG1)
"""
import json
import time
import threading
import hashlib
from pathlib import Path
from datetime import datetime


class AutoRecorder:
    """Full auto recorder — Desktop export"""

    def __init__(self, dxg_instance, gui_window=None):
        self.dxg = dxg_instance
        self.gui = gui_window
        self.recording = False
        self.start_time = time.time()

        # Data
        self.clicks = []
        self.keys = []
        self.mouse = []
        self.frida_events = []
        self.functions = []
        self.rtti_classes = []
        self.vtables = []
        self.strings = []
        self.hooks = []
        self.sources = {}
        self.behaviors = []

        # Desktop folder
        self.desktop = self._find_desktop()
        self.game_name = "unknown"
        self.session_dir = None
        self._lock = threading.Lock()

    def _find_desktop(self):
        """Find Desktop folder"""
        candidates = [
            Path.home() / "Desktop",
            Path.home() / "OneDrive" / "Desktop",
            Path.home() / "سطح المكتب",
        ]
        for c in candidates:
            if c.exists():
                return c
        # Fallback
        desktop = Path.home() / "Desktop"
        desktop.mkdir(parents=True, exist_ok=True)
        return desktop

    def log(self, msg):
        """Log"""
        if self.gui:
            try:
                self.gui.log(msg)
            except Exception:
                pass
        else:
            print(msg)

    def _sanitize(self, name):
        """Sanitize folder name"""
        return "".join(c if c.isalnum() or c in "-_" else "_" for c in name)

    # ============================================
    # START RECORDING
    # ============================================
    def start(self, game_name="game"):
        """Start recording"""
        if self.recording:
            return

        self.game_name = self._sanitize(game_name)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        folder_name = f"DXG1_{self.game_name}_{timestamp}"

        # Create on Desktop
        self.session_dir = self.desktop / "DXG1" / folder_name
        self.session_dir.mkdir(parents=True, exist_ok=True)

        # Create subfolders
        for sub in [
            "clicks", "keys", "mouse", "frida",
            "functions", "rtti", "vtables", "strings",
            "hooks", "sources", "behaviors", "reports"
        ]:
            (self.session_dir / sub).mkdir(exist_ok=True)

        # Save session info
        (self.session_dir / "session.json").write_text(
            json.dumps({
                "game": self.game_name,
                "started": datetime.now().isoformat(),
                "pid": getattr(self.dxg, "pid", None),
                "exe": getattr(self.dxg, "proc_exe", ""),
            }, indent=2),
            encoding="utf-8"
        )

        self.recording = True
        self.start_time = time.time()

        self.log("=" * 50)
        self.log("  AUTO RECORDER STARTED")
        self.log(f"  Folder: {self.session_dir}")
        self.log("=" * 50)

        # Start monitor thread
        threading.Thread(target=self._monitor_loop, daemon=True).start()

    def stop(self):
        """Stop + save everything"""
        if not self.recording:
            return

        self.recording = False
        time.sleep(0.3)

        # Save all
        self._save_all()

        self.log("")
        self.log("=" * 50)
        self.log("  AUTO RECORDER STOPPED")
        self.log(f"  Folder: {self.session_dir}")
        self.log(f"  Clicks: {len(self.clicks)}")
        self.log(f"  Keys: {len(self.keys)}")
        self.log(f"  Mouse: {len(self.mouse)}")
        self.log(f"  Frida events: {len(self.frida_events)}")
        self.log("=" * 50)

    # ============================================
    # MONITOR LOOP
    # ============================================
    def _monitor_loop(self):
        """Monitor clicks/mouse/keys"""
        while self.recording:
            try:
                # Get Frida events
                if self.dxg.frida and self.dxg.frida.events:
                    for evt in self.dxg.frida.events[-50:]:
                        self.record_frida(evt)

                    if len(self.dxg.frida.events) > 500:
                        self.dxg.frida.events = self.dxg.frida.events[-250:]

                # Record from Frida click_logger
                self._process_clicks()

                time.sleep(0.1)
            except Exception:
                time.sleep(0.5)

    def _process_clicks(self):
        """Process clicks from Frida"""
        try:
            if not self.dxg.frida:
                return

            for evt in self.dxg.frida.events:
                if evt.get("type") == "click":
                    vkey = evt.get("vkey", 0)
                    bt = evt.get("backtrace", [])
                    ts = evt.get("ts", time.time())

                    entry = {
                        "ts": ts,
                        "vkey": vkey,
                        "key_name": self._vkey_name(vkey),
                        "backtrace": bt[:8],
                    }
                    self.clicks.append(entry)

                    # Extract function from backtrace
                    for func in bt[:3]:
                        if func and func not in self.functions:
                            self.functions.append({
                                "name": func,
                                "source": "click_backtrace",
                                "triggered_by": self._vkey_name(vkey),
                            })
        except Exception:
            pass

    def _vkey_name(self, vkey):
        """Convert vkey to name"""
        names = {
            0x01: "LeftClick", 0x02: "RightClick",
            0x41: "A", 0x44: "D", 0x53: "S", 0x57: "W",
            0x20: "Space", 0x0D: "Enter", 0x1B: "Escape",
        }
        return names.get(vkey, f"VK_{vkey:02x}")

    # ============================================
    # RECORD METHODS
    # ============================================
    def record_frida(self, event):
        """Record Frida event"""
        if not self.recording:
            return
        with self._lock:
            self.frida_events.append(event)
            if len(self.frida_events) > 100000:
                self.frida_events = self.frida_events[-50000:]

    def record_function(self, name, addr, source="unknown"):
        """Record a function"""
        if not self.recording:
            return
        self.functions.append({
            "name": name,
            "addr": hex(addr) if isinstance(addr, int) else addr,
            "source": source,
        })

    def record_rtti_class(self, name, addr, methods=None):
        """Record RTTI class"""
        if not self.recording:
            return
        self.rtti_classes.append({
            "name": name,
            "addr": hex(addr) if isinstance(addr, int) else addr,
            "methods": methods or [],
        })

    def record_vtable(self, addr, count, targets=None):
        """Record vtable"""
        if not self.recording:
            return
        self.vtables.append({
            "addr": hex(addr) if isinstance(addr, int) else addr,
            "count": count,
            "targets": targets or [],
        })

    def record_string(self, addr, text):
        """Record string"""
        if not self.recording:
            return
        self.strings.append({
            "addr": hex(addr) if isinstance(addr, int) else addr,
            "text": text[:500],
        })

    # ============================================
    # RTTI → FUNCTIONS LINKING
    # ============================================
    def link_rtti_to_functions(self):
        """Link RTTI classes to functions"""
        self.log("Linking RTTI to functions...")
        links = []

        for cls in self.rtti_classes:
            cls_name = cls.get("name", "")
            cls_addr = cls.get("addr", "")

            # Find functions near class address
            for func in self.functions:
                func_addr = func.get("addr", "")
                if func_addr and cls_addr:
                    try:
                        a1 = int(func_addr, 16) if isinstance(func_addr, str) else func_addr
                        a2 = int(cls_addr, 16) if isinstance(cls_addr, str) else cls_addr
                        if abs(a1 - a2) < 0x1000:
                            links.append({
                                "class": cls_name,
                                "function": func.get("name"),
                                "class_addr": cls_addr,
                                "func_addr": func_addr,
                            })
                    except Exception:
                        pass

        if links:
            self.log(f"Linked: {len(links)} RTTI-Function pairs")
            (self.session_dir / "rtti" / "rtti_function_links.json").write_text(
                json.dumps(links, indent=2),
                encoding="utf-8"
            )

        return links

    # ============================================
    # SAVE TO DESKTOP
    # ============================================
    def _save_all(self):
        """Save everything to Desktop"""
        if not self.session_dir:
            return

        self.log("Saving to Desktop...")

        # 1. Clicks
        (self.session_dir / "clicks" / "all_clicks.json").write_text(
            json.dumps(self.clicks, indent=2, default=str),
            encoding="utf-8"
        )

        # Human-readable clicks
        click_lines = ["DXG Click Log", "=" * 60, ""]
        for c in self.clicks:
            click_lines.append(
                f"[{c['ts']:.2f}s] {c['key_name']:15} -> {c.get('backtrace', ['?'])[0]}"
            )
        (self.session_dir / "clicks" / "clicks.log").write_text(
            "\n".join(click_lines),
            encoding="utf-8"
        )

        # 2. Functions
        (self.session_dir / "functions" / "functions.json").write_text(
            json.dumps(self.functions, indent=2, default=str),
            encoding="utf-8"
        )

        # 3. RTTI
        (self.session_dir / "rtti" / "classes.json").write_text(
            json.dumps(self.rtti_classes, indent=2, default=str),
            encoding="utf-8"
        )

        # 4. Vtables
        (self.session_dir / "vtables" / "vtables.json").write_text(
            json.dumps(self.vtables, indent=2, default=str),
            encoding="utf-8"
        )

        # 5. Strings
        (self.session_dir / "strings" / "strings.json").write_text(
            json.dumps(self.strings, indent=2, default=str),
            encoding="utf-8"
        )

        # 6. Frida events
        (self.session_dir / "frida" / "events.json").write_text(
            json.dumps(self.frida_events, indent=2, default=str),
            encoding="utf-8"
        )

        # 7. Link RTTI to functions
        self.link_rtti_to_functions()

        # 8. Generate source code from clicks
        self._generate_source_from_clicks()

        # 9. Summary
        self._write_summary()

        self.log(f"All saved: {self.session_dir}")

    def _generate_source_from_clicks(self):
        """Generate source code from clicks + functions"""
        lines = [
            "// DXG Auto-Generated Source",
            f"// Game: {self.game_name}",
            f"// Generated: {datetime.now().isoformat()}",
            "",
            "#include <stdint.h>",
            "",
        ]

        # Group functions by trigger
        by_trigger = {}
        for func in self.functions:
            trigger = func.get("triggered_by", "unknown")
            if trigger not in by_trigger:
                by_trigger[trigger] = []
            by_trigger[trigger].append(func)

        for trigger, funcs in by_trigger.items():
            lines.append(f"// === Triggered by: {trigger} ===")
            for f in funcs[:20]:
                name = f.get("name", "unknown")
                lines.append(f"void {name}(void) {{")
                lines.append(f"    // Triggered by: {trigger}")
                lines.append(f"}}")
                lines.append("")

        # All functions
        lines.append("// === All Functions ===")
        for f in self.functions[:500]:
            name = f.get("name", "unknown")
            addr = f.get("addr", "?")
            lines.append(f"// {name} @ {addr}")

        (self.session_dir / "sources" / "auto_source.c").write_text(
            "\n".join(lines),
            encoding="utf-8"
        )

    def _write_summary(self):
        """Write summary"""
        duration = time.time() - self.start_time

        summary = f"""
╔══════════════════════════════════════════════════════════╗
║       DXG1 — Auto Recording Summary                     ║
╚══════════════════════════════════════════════════════════╝

Game: {self.game_name}
Session: {self.session_dir.name}
Duration: {duration:.1f} seconds
Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}

──────────────────────────────────────────────────────────
  STATISTICS
──────────────────────────────────────────────────────────
  Clicks:           {len(self.clicks)}
  Keys:             {len(self.keys)}
  Mouse moves:      {len(self.mouse)}
  Frida events:     {len(self.frida_events)}
  Functions:        {len(self.functions)}
  RTTI classes:     {len(self.rtti_classes)}
  Vtables:          {len(self.vtables)}
  Strings:          {len(self.strings)}

──────────────────────────────────────────────────────────
  FOLDER STRUCTURE
──────────────────────────────────────────────────────────
  clicks/      → All clicks during gameplay
  keys/        → Key presses
  mouse/       → Mouse movements
  frida/       → Frida hook events
  functions/   → All functions
  rtti/        → RTTI classes + links
  vtables/     → Vtables
  strings/     → All strings
  sources/     → Auto-generated C source
  reports/     → Reports

──────────────────────────────────────────────────────────
  QUICK ACCESS
──────────────────────────────────────────────────────────
  All clicks:      clicks/all_clicks.json
  Click log:       clicks/clicks.log
  All functions:   functions/functions.json
  RTTI classes:    rtti/classes.json
  RTTI links:      rtti/rtti_function_links.json
  Auto source:     sources/auto_source.c

© 2026 — DXG1 Auto System
"""
        (self.session_dir / "SUMMARY.txt").write_text(summary, encoding="utf-8")
        (self.session_dir / "README.txt").write_text(summary, encoding="utf-8")
