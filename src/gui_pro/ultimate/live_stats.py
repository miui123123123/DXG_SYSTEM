"""
Live Stats — Real-time analysis dashboard
"""
import time
from collections import defaultdict, deque
from threading import Lock


class LiveStats:
    """Track analysis statistics"""

    def __init__(self):
        self.lock = Lock()
        self.start_time = time.time()

        # Counters
        self.counters = defaultdict(int)

        # Recent events
        self.recent_functions = deque(maxlen=100)
        self.recent_strings = deque(maxlen=100)
        self.recent_calls = deque(maxlen=100)

        # Rates
        self.functions_per_sec = 0
        self.strings_per_sec = 0

    def inc(self, key, amount=1):
        with self.lock:
            self.counters[key] += amount

    def add_function(self, name, addr):
        with self.lock:
            self.recent_functions.append({
                "name": name,
                "addr": addr,
                "ts": time.time() - self.start_time,
            })
            self.counters["functions"] += 1

    def add_string(self, s, addr):
        with self.lock:
            self.recent_strings.append({
                "str": s[:100],
                "addr": addr,
                "ts": time.time() - self.start_time,
            })
            self.counters["strings"] += 1

    def add_call(self, name):
        with self.lock:
            self.recent_calls.append({
                "name": name,
                "ts": time.time() - self.start_time,
            })
            self.counters["calls"] += 1

    def get_stats(self):
        with self.lock:
            uptime = time.time() - self.start_time
            return {
                "uptime": round(uptime, 1),
                "functions": self.counters.get("functions", 0),
                "strings": self.counters.get("strings", 0),
                "calls": self.counters.get("calls", 0),
                "regions": self.counters.get("regions", 0),
                "symbols": self.counters.get("symbols", 0),
                "rtti": self.counters.get("rtti", 0),
                "functions_per_sec": round(self.counters.get("functions", 0) / max(uptime, 1), 1),
                "strings_per_sec": round(self.counters.get("strings", 0) / max(uptime, 1), 1),
                "recent_functions": list(self.recent_functions)[-10:],
                "recent_strings": list(self.recent_strings)[-10:],
            }

    def reset(self):
        with self.lock:
            self.counters.clear()
            self.recent_functions.clear()
            self.recent_strings.clear()
            self.recent_calls.clear()
            self.start_time = time.time()


# ============================================
# 9. ANTI-PROTECTION — يكشف أنواع الحماية
# ============================================
class AntiProtection:
    """Detect and analyze protections"""

    def __init__(self, scanner=None):
        self.scanner = scanner
        self.detections = []

    def detect_all(self):
        """Detect all protections"""
        self.detections = []

        if not self.scanner:
            return self.detections

        regions = self.scanner.list_regions()

        # 1. Detect packing (high entropy in .text)
        for r in regions:
            path = r.get("path", "").lower()
            if "text" in path or "code" in path:
                data = self.scanner.read(r["start"], min(r["size"], 8192))
                if data:
                    ent = self._entropy(data)
                    if ent > 7.5:
                        self.detections.append({
                            "type": "packer",
                            "reason": f"High entropy in .text: {ent:.2f}",
                            "addr": hex(r["start"]),
                            "severity": "high",
                        })

        # 2. Detect anti-debug (IsDebuggerPresent)
        try:
            k32 = self.scanner.get_module_base("kernel32.dll") if hasattr(self.scanner, "get_module_base") else None
            if k32:
                self.detections.append({
                    "type": "anti_debug_available",
                    "reason": "kernel32.dll loaded",
                })
        except Exception:
            pass

        # 3. Detect VMP/Themida sections
        for r in regions:
            path = r.get("path", "").lower()
            for protection in [".vmp", ".themida", ".winlice", ".enigma"]:
                if protection in path:
                    self.detections.append({
                        "type": "commercial_protection",
                        "reason": f"Section: {protection}",
                        "severity": "critical",
                    })

        return self.detections

    def _entropy(self, data):
        """Calculate entropy"""
        import math
        from collections import Counter
        if not data:
            return 0
        c = Counter(data)
        n = len(data)
        return -sum((v/n) * math.log2(v/n) for v in c.values())

    def report(self):
        return {
            "total_detections": len(self.detections),
            "detections": self.detections,
        }
