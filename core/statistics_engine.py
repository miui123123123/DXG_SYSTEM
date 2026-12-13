"""
Statistics Engine - Real-time stats
"""
import time
from collections import defaultdict


class StatisticsEngine:
    def __init__(self):
        self.start_time = time.time()
        self.counters = defaultdict(int)
        self.timers = {}
        self.history = []

    def inc(self, key, amount=1):
        self.counters[key] += amount

    def set(self, key, value):
        self.counters[key] = value

    def timer_start(self, name):
        self.timers[name] = time.time()

    def timer_end(self, name):
        if name in self.timers:
            elapsed = time.time() - self.timers[name]
            self.counters[f"time_{name}"] = round(elapsed, 3)
            del self.timers[name]
            return elapsed
        return 0

    def snapshot(self):
        return {
            "uptime": round(time.time() - self.start_time, 2),
            "counters": dict(self.counters),
            "timers_active": list(self.timers.keys()),
        }

    def report(self):
        s = self.snapshot()
        lines = [
            "=" * 50,
            "Statistics Report",
            "=" * 50,
            f"Uptime: {s['uptime']}s",
            "",
            "Counters:",
        ]
        for k, v in sorted(s["counters"].items()):
            lines.append(f"  {k:30s} = {v}")
        return "\n".join(lines)
