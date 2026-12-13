"""
Desktop Export - Save everything to Desktop folder
"""
import os
import json
import time
from pathlib import Path
from datetime import datetime
from typing import Dict, List


class DesktopExporter:
    """
    Creates a folder on Desktop with:
    - clicks/       (all clicks during gameplay)
    - source/       (reconstructed source code)
    - analysis/     (all analysis results)
    - strings/      (all extracted strings)
    - functions/    (function details)
    - rtti/         (RTTI classes)
    - hooks/        (frida hook events)
    - raw/          (raw dumps)
    """

    def __init__(self, game_name="unknown"):
        self.game_name = self._sanitize(game_name)
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.start_time = time.time()

        # Find Desktop
        self.desktop = self._find_desktop()
        self.base_dir = self.desktop / f"DXG_{self.game_name}_{self.session_id}"

        # Create structure
        self._create_structure()

        # Data buffers
        self.clicks = []
        self.functions = []
        self.strings = []
        self.rtti_classes = []
        self.hook_events = []
        self.source_files = {}

    def _find_desktop(self):
        """Find Desktop folder"""
        candidates = [
            Path.home() / "Desktop",
            Path.home() / "OneDrive" / "Desktop",
            Path.home() / "سطح المكتب",
            Path(os.environ.get("USERPROFILE", "")) / "Desktop",
            Path(os.environ.get("USERPROFILE", "")) / "OneDrive" / "Desktop",
        ]

        for c in candidates:
            if c.exists():
                return c

        # Fallback: create Desktop
        desktop = Path.home() / "Desktop"
        desktop.mkdir(parents=True, exist_ok=True)
        return desktop

    def _sanitize(self, name):
        """Sanitize folder name"""
        return "".join(c if c.isalnum() or c in "-_" else "_" for c in name)

    def _create_structure(self):
        """Create folder structure"""
        self.base_dir.mkdir(parents=True, exist_ok=True)

        subdirs = [
            "clicks",
            "source",
            "analysis",
            "strings",
            "functions",
            "rtti",
            "hooks",
            "raw",
            "sessions",
            "dlls",
        ]

        for subdir in subdirs:
            (self.base_dir / subdir).mkdir(exist_ok=True)

    # ============================================
    # DATA RECORDING
    # ============================================
    def record_click(self, vkey, function_name=None, addr=None, extra=None):
        """Record a click"""
        entry = {
            "ts": time.time() - self.start_time,
            "vkey": vkey,
            "key_name": self._vkey_name(vkey),
            "function": function_name,
            "addr": hex(addr) if addr else None,
            "extra": extra or {},
        }
        self.clicks.append(entry)
        return entry

    def _vkey_name(self, vkey):
        """Convert vkey to name"""
        names = {
            0x01: "LeftClick", 0x02: "RightClick",
            0x41: "A", 0x44: "D", 0x53: "S", 0x57: "W",
            0x20: "Space", 0x0D: "Enter", 0x1B: "Escape",
            0x10: "Shift", 0x11: "Ctrl", 0x12: "Alt",
        }
        return names.get(vkey, f"Key_{vkey:02x}")

    def record_function(self, addr, name, source="unknown", size=0, decompiled=None):
        """Record a function"""
        entry = {
            "addr": hex(addr) if isinstance(addr, int) else addr,
            "name": name,
            "source": source,
            "size": size,
            "decompiled": decompiled,
            "ts": time.time() - self.start_time,
        }
        self.functions.append(entry)
        return entry

    def record_string(self, addr, text, encoding="ascii"):
        """Record a string"""
        entry = {
            "addr": hex(addr) if isinstance(addr, int) else addr,
            "text": text[:500],
            "encoding": encoding,
            "ts": time.time() - self.start_time,
        }
        self.strings.append(entry)
        return entry

    def record_rtti(self, name, addr, methods=None):
        """Record RTTI class"""
        entry = {
            "name": name,
            "addr": hex(addr) if isinstance(addr, int) else addr,
            "methods": methods or [],
            "ts": time.time() - self.start_time,
        }
        self.rtti_classes.append(entry)
        return entry

    def record_hook(self, event_type, data):
        """Record hook event"""
        entry = {
            "type": event_type,
            "data": data,
            "ts": time.time() - self.start_time,
        }
        self.hook_events.append(entry)
        return entry

    def add_source_file(self, name, content):
        """Add a source file"""
        self.source_files[name] = content

    # ============================================
    # EXPORT
    # ============================================
    def export_all(self):
        """Export everything to disk"""
        results = {
            "base_dir": str(self.base_dir),
            "files_written": 0,
        }

        try:
            # 1. Clicks
            self._save_clicks()
            results["files_written"] += 1

            # 2. Functions
            self._save_functions()
            results["files_written"] += 1

            # 3. Strings
            self._save_strings()
            results["files_written"] += 1

            # 4. RTTI
            self._save_rtti()
            results["files_written"] += 1

            # 5. Hooks
            self._save_hooks()
            results["files_written"] += 1

            # 6. Source files
            for name, content in self.source_files.items():
                safe = "".join(c if c.isalnum() or c in "-_." else "_" for c in name)
                (self.base_dir / "source" / safe).write_text(content, encoding="utf-8")
                results["files_written"] += 1

            # 7. Summary
            self._save_summary()
            results["files_written"] += 1

            # 8. Full JSON
            self._save_full_json()
            results["files_written"] += 1

        except Exception as e:
            results["error"] = str(e)

        return results

    def _save_clicks(self):
        """Save clicks"""
        # JSON
        (self.base_dir / "clicks" / "all_clicks.json").write_text(
            json.dumps(self.clicks, indent=2, default=str),
            encoding="utf-8"
        )

        # Text (human readable)
        lines = ["DXG Click Log", "=" * 60, ""]
        for c in self.clicks:
            lines.append(
                f"[{c['ts']:8.2f}s] {c['key_name']:15} "
                f"→ {c.get('function', '?'):30} @ {c.get('addr', '?')}"
            )

        (self.base_dir / "clicks" / "clicks.log").write_text(
            "\n".join(lines),
            encoding="utf-8"
        )

    def _save_functions(self):
        """Save functions"""
        (self.base_dir / "functions" / "all_functions.json").write_text(
            json.dumps(self.functions, indent=2, default=str),
            encoding="utf-8"
        )

        # C source for each decompiled function
        for func in self.functions:
            if func.get("decompiled"):
                name = "".join(c if c.isalnum() or c in "-_" else "_" for c in func["name"])
                (self.base_dir / "source" / f"{name}.c").write_text(
                    func["decompiled"],
                    encoding="utf-8"
                )

    def _save_strings(self):
        """Save strings"""
        # JSON
        (self.base_dir / "strings" / "all_strings.json").write_text(
            json.dumps(self.strings, indent=2, default=str),
            encoding="utf-8"
        )

        # Text
        lines = ["DXG Extracted Strings", "=" * 60, ""]
        for s in self.strings[:10000]:
            lines.append(f"{s['addr']}  {s['text']}")

        (self.base_dir / "strings" / "strings.txt").write_text(
            "\n".join(lines),
            encoding="utf-8"
        )

    def _save_rtti(self):
        """Save RTTI"""
        (self.base_dir / "rtti" / "classes.json").write_text(
            json.dumps(self.rtti_classes, indent=2, default=str),
            encoding="utf-8"
        )

    def _save_hooks(self):
        """Save hooks"""
        (self.base_dir / "hooks" / "events.json").write_text(
            json.dumps(self.hook_events, indent=2, default=str),
            encoding="utf-8"
        )

    def _save_summary(self):
        """Save summary"""
        duration = time.time() - self.start_time

        summary = f"""
╔══════════════════════════════════════════════════════════╗
║       GameReaper DXG v23 — Session Summary              ║
╚══════════════════════════════════════════════════════════╝

Game: {self.game_name}
Session ID: {self.session_id}
Date: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}
Duration: {duration:.1f} seconds

──────────────────────────────────────────────────────────
  STATISTICS
──────────────────────────────────────────────────────────
  Clicks recorded:     {len(self.clicks)}
  Functions found:     {len(self.functions)}
  Strings extracted:   {len(self.strings)}
  RTTI classes:        {len(self.rtti_classes)}
  Hook events:         {len(self.hook_events)}
  Source files:        {len(self.source_files)}

──────────────────────────────────────────────────────────
  FOLDER STRUCTURE
──────────────────────────────────────────────────────────
  clicks/      → All clicks during gameplay
  source/      → Reconstructed C source code
  analysis/    → Analysis results
  strings/     → All extracted strings
  functions/   → Function details
  rtti/        → RTTI class info
  hooks/       → Frida hook events
  raw/         → Raw memory dumps
  sessions/    → Session history

──────────────────────────────────────────────────────────
  QUICK ACCESS
──────────────────────────────────────────────────────────
  Full report:     analysis/full_report.json
  Summary:         analysis/summary.txt
  Click log:       clicks/clicks.log
  All strings:     strings/strings.txt
  All functions:   functions/all_functions.json

© 2026 — GameReaper DXG
"""

        (self.base_dir / "analysis" / "summary.txt").write_text(
            summary,
            encoding="utf-8"
        )

        # Also as README
        (self.base_dir / "README.txt").write_text(summary, encoding="utf-8")

    def _save_full_json(self):
        """Save complete JSON"""
        full = {
            "game": self.game_name,
            "session_id": self.session_id,
            "duration": time.time() - self.start_time,
            "clicks": self.clicks,
            "functions": self.functions,
            "strings": self.strings[:5000],
            "rtti_classes": self.rtti_classes,
            "hook_events": self.hook_events[:10000],
            "source_files": list(self.source_files.keys()),
        }

        (self.base_dir / "analysis" / "full_report.json").write_text(
            json.dumps(full, indent=2, default=str),
            encoding="utf-8"
        )

    def get_path(self):
        return str(self.base_dir)
