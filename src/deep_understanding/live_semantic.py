"""
Live Semantic - يبني دلالات اللعبة أثناء عملها

يجمع:
- Frida events
- Memory watch
- API correlations
- User clicks

→ يولّد "خريطة معنى" للعبة
"""
from collections import defaultdict
import time


class LiveSemantic:
    """Builds semantic map from live events"""

    def __init__(self):
        self.entities = {}  # entity_type → instances
        self.behaviors = defaultdict(list)
        self.timeline = []
        self.current_state = "idle"

    def process_event(self, event):
        """Process a single event"""
        t = event.get("type")
        ts = event.get("ts", time.time())

        # CALL events
        if t == "call":
            name = event.get("name", "?")
            self.behaviors[name].append({
                "ts": ts,
                "caller": event.get("caller"),
                "args": event.get("args", []),
            })
            self.timeline.append({
                "ts": ts,
                "event": "call",
                "target": name,
            })

        # CLICK events
        elif t == "click":
            vkey = event.get("vkey")
            self.timeline.append({
                "ts": ts,
                "event": "click",
                "key": vkey,
            })

        # API events
        elif t == "api":
            self.timeline.append({
                "ts": ts,
                "event": "api",
                "dll": event.get("dll"),
                "fn": event.get("fn"),
            })

    def identify_entities(self, events):
        """Identify game entities from events"""
        # Look for repeated patterns
        key_uses = defaultdict(list)

        for e in events:
            if e.get("type") == "click":
                vkey = e.get("vkey")
                # Find recent calls
                recent_calls = [
                    c for c in self.timeline[-20:]
                    if c.get("event") == "call"
                ]
                for c in recent_calls[-5:]:
                    key_uses[vkey].append(c["target"])

        # Group: if key X always calls function Y
        for vkey, targets in key_uses.items():
            counts = defaultdict(int)
            for t in targets:
                counts[t] += 1
            top = sorted(counts.items(), key=lambda x: -x[1])[:3]

            # Guess meaning
            key_name = self._vkey_name(vkey)
            for func_name, count in top:
                if count >= 3:
                    self.behaviors[f"key_{key_name}"].append(func_name)

        return dict(self.behaviors)

    def _vkey_name(self, vkey):
        """Convert vkey to name"""
        mapping = {
            0x41: "A", 0x44: "D", 0x53: "S", 0x57: "W",
            0x20: "Space", 0x0D: "Enter", 0x1B: "Esc",
            0x01: "LClick", 0x02: "RClick",
        }
        return mapping.get(vkey, f"Key{vkey}")

    def infer_state(self):
        """Infer current game state"""
        recent = self.timeline[-100:]
        if not recent:
            return "idle"

        now = time.time()
        recent_5s = [e for e in recent if now - e["ts"] < 5]

        clicks = sum(1 for e in recent_5s if e.get("event") == "click")
        calls = sum(1 for e in recent_5s if e.get("event") == "call")
        apis = sum(1 for e in recent_5s if e.get("event") == "api")

        if clicks > 10 and calls > 50:
            return "playing_intense"
        elif clicks > 5:
            return "playing"
        elif calls > 20:
            return "processing"
        elif apis > 20:
            return "loading"
        elif clicks == 0 and calls < 5:
            return "idle"
        else:
            return "unknown"

    def report(self):
        return {
            "current_state": self.infer_state(),
            "total_behaviors": len(self.behaviors),
            "total_events": len(self.timeline),
            "entities": self.identify_entities([]),
        }
