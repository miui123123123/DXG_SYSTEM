"""
Quantum State - The complete live snapshot of the game
Everything about the target at any moment in time
"""
import time
import json
from collections import defaultdict
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class QuantumState:
    """Live, evolving representation of the game"""

    def __init__(self):
        self.start_time = time.time()
        self.last_update = time.time()

        # Live metrics
        self.functions_seen = set()
        self.functions_called = defaultdict(int)  # func -> count
        self.functions_recent = []  # last N calls

        # Memory activity
        self.memory_reads = defaultdict(int)   # addr -> count
        self.memory_writes = defaultdict(int)  # addr -> count
        self.hot_addresses = set()  # frequently accessed

        # User interaction
        self.clicks = []
        self.click_to_func = defaultdict(list)  # vkey -> [func names]

        # API calls
        self.api_calls = defaultdict(int)
        self.api_sequences = []  # last N sequences

        # Behavioral
        self.flow_state = "idle"  # idle, loading, playing, paused
        self.confidence = 0.0

        # Predictions
        self.predictions = []  # list of predicted functions

        # Anomalies
        self.anomalies = []  # weird patterns

        # Heat scores (per function)
        self.heat_scores = defaultdict(float)

    def mark_function_called(self, name, addr=""):
        key = f"{name}@{addr}" if addr else name
        self.functions_called[key] += 1
        self.functions_seen.add(key)
        self.functions_recent.append({
            "ts": time.time() - self.start_time,
            "name": name,
            "addr": addr,
        })
        if len(self.functions_recent) > 1000:
            self.functions_recent = self.functions_recent[-500:]

    def mark_click(self, vkey, recent_funcs=None):
        entry = {
            "ts": time.time() - self.start_time,
            "vkey": vkey,
            "funcs": recent_funcs or [],
        }
        self.clicks.append(entry)
        for fn in (recent_funcs or []):
            self.click_to_func[vkey].append(fn)

    def mark_memory_access(self, addr, write=False):
        if write:
            self.memory_writes[addr] += 1
        else:
            self.memory_reads[addr] += 1
        total = self.memory_reads[addr] + self.memory_writes[addr]
        if total > 10:
            self.hot_addresses.add(addr)

    def mark_api(self, dll, fn):
        key = f"{dll}!{fn}"
        self.api_calls[key] += 1
        self.api_sequences.append({"ts": time.time() - self.start_time, "api": key})
        if len(self.api_sequences) > 500:
            self.api_sequences = self.api_sequences[-250:]

    def update_heat(self, func_name, delta=1.0):
        """Increase heat for a function"""
        self.heat_scores[func_name] = self.heat_scores.get(func_name, 0) + delta

    def decay_heat(self, factor=0.99):
        """Heat decays over time (recently used = hotter)"""
        for k in list(self.heat_scores):
            self.heat_scores[k] *= factor
            if self.heat_scores[k] < 0.1:
                del self.heat_scores[k]

    def top_hot_functions(self, n=20):
        return sorted(self.heat_scores.items(), key=lambda x: -x[1])[:n]

    def snapshot(self):
        """Full state snapshot"""
        return {
            "uptime": round(time.time() - self.start_time, 2),
            "functions_total": len(self.functions_seen),
            "functions_called": len(self.functions_called),
            "total_calls": sum(self.functions_called.values()),
            "hot_addresses": len(self.hot_addresses),
            "clicks": len(self.clicks),
            "api_calls": sum(self.api_calls.values()),
            "flow_state": self.flow_state,
            "confidence": self.confidence,
            "predictions": len(self.predictions),
            "anomalies": len(self.anomalies),
        }

    def save(self, name="quantum_state.json"):
        out = DXG_ROOT / "reports" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "snapshot": self.snapshot(),
            "top_hot": self.top_hot_functions(50),
            "top_calls": sorted(self.functions_called.items(), key=lambda x: -x[1])[:100],
            "top_apis": sorted(self.api_calls.items(), key=lambda x: -x[1])[:50],
            "recent_calls": self.functions_recent[-200:],
            "click_map": {str(k): v[:20] for k, v in self.click_to_func.items()},
            "hot_addresses": [hex(a) for a in list(self.hot_addresses)[:100]],
        }
        out.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        return out
