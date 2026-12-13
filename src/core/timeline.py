"""
Timeline - Records every important event with timestamps
"""
import json
import time
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class Timeline:
    def __init__(self):
        self.start = time.time()
        self.events = []

    def add(self, kind, description, data=None):
        entry = {
            "ts": round(time.time() - self.start, 3),
            "kind": kind,
            "desc": description,
            "data": data or {},
        }
        self.events.append(entry)
        return entry

    def get_events(self, kind=None):
        if kind:
            return [e for e in self.events if e["kind"] == kind]
        return self.events

    def save(self, name="timeline.json"):
        out = DXG_ROOT / "reports" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(self.events, indent=2, default=str), encoding="utf-8")
        return out
