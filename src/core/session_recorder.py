"""Session Recorder - Timeline of all events"""
import json
import time
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class SessionRecorder:
    def __init__(self):
        self.timeline = []
        self.start_ts = time.time()
        self.marks = []

    def record(self, kind, data):
        entry = {
            "ts": time.time() - self.start_ts,
            "kind": kind,
            "data": data,
        }
        self.timeline.append(entry)
        return entry

    def mark(self, label):
        m = {"label": label, "ts": time.time() - self.start_ts}
        self.marks.append(m)
        return m

    def save(self, name="timeline.json"):
        out = DXG_ROOT / "reports" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "start": datetime.fromtimestamp(self.start_ts).isoformat(),
            "duration": time.time() - self.start_ts,
            "events": self.timeline,
            "marks": self.marks,
        }
        out.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        return out

    def summary(self):
        kinds = {}
        for e in self.timeline:
            kinds[e["kind"]] = kinds.get(e["kind"], 0) + 1
        return kinds
