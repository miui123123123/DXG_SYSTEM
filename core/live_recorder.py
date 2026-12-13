"""
Live Recorder - Records everything while you play
"""
import time
import threading
import json
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class LiveRecorder:
    """
    يسجل بشكل مستمر:
    - Frida events (calls, clicks, api)
    - Memory snapshots كل N ثواني
    - Statistics
    - Timeline
    """

    def __init__(self, scanner=None, frida_engine=None, interval=5):
        self.scanner = scanner
        self.frida = frida_engine
        self.interval = interval
        self.running = False
        self.thread = None
        self.snapshots = []
        self.timeline = []
        self.stats = {
            "start": None,
            "duration": 0,
            "snapshots": 0,
            "events": 0,
            "clicks": 0,
            "api_calls": 0,
        }
        self.session_dir = None
        self._lock = threading.Lock()

    def start(self, session_name=None):
        """Start recording"""
        if self.running:
            return {"error": "already running"}

        session_name = session_name or datetime.now().strftime("session_%Y%m%d_%H%M%S")
        self.session_dir = DXG_ROOT / "sessions" / session_name
        self.session_dir.mkdir(parents=True, exist_ok=True)

        self.running = True
        self.stats["start"] = time.time()
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

        return {
            "status": "recording",
            "session": str(self.session_dir),
            "interval": self.interval,
        }

    def _loop(self):
        while self.running:
            try:
                self._take_snapshot()
                self._update_stats()
                time.sleep(self.interval)
            except Exception as e:
                self._log({"type": "error", "msg": str(e)})

    def _take_snapshot(self):
        if not self.scanner:
            return
        try:
            snapshot = {
                "ts": time.time(),
                "regions": len(self.scanner.maps),
                "total_rss": sum(m["size"] for m in self.scanner.maps),
            }
            with self._lock:
                self.snapshots.append(snapshot)
                self.stats["snapshots"] += 1
        except Exception:
            pass

    def _update_stats(self):
        self.stats["duration"] = time.time() - self.stats["start"]
        if self.frida:
            self.stats["events"] = len(self.frida.events)

    def record_event(self, event):
        """Record a single event (call from Frida)"""
        entry = {
            "ts": time.time() - self.stats["start"],
            "event": event,
        }
        with self._lock:
            self.timeline.append(entry)
            self.stats["events"] += 1
            if event.get("type") == "click":
                self.stats["clicks"] += 1
            elif event.get("type") == "api":
                self.stats["api_calls"] += 1

    def _log(self, entry):
        with self._lock:
            self.timeline.append({"ts": time.time(), "log": entry})

    def stop(self):
        """Stop and save everything"""
        self.running = False
        if self.thread:
            self.thread.join(timeout=3)

        self.stats["end"] = time.time()
        self.stats["total_duration"] = self.stats["end"] - self.stats["start"]

        # Save all
        if self.session_dir:
            (self.session_dir / "stats.json").write_text(
                json.dumps(self.stats, indent=2, default=str),
                encoding="utf-8"
            )
            (self.session_dir / "timeline.json").write_text(
                json.dumps(self.timeline, indent=2, default=str),
                encoding="utf-8"
            )
            (self.session_dir / "snapshots.json").write_text(
                json.dumps(self.snapshots, indent=2, default=str),
                encoding="utf-8"
            )

            # Frida events
            if self.frida and self.frida.events:
                (self.session_dir / "frida_events.json").write_text(
                    json.dumps(self.frida.events, indent=2, default=str),
                    encoding="utf-8"
                )

        return {
            "stopped": True,
            "session": str(self.session_dir),
            "stats": self.stats,
        }

    def get_stats(self):
        with self._lock:
            return dict(self.stats)
