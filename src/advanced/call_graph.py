"""Call Graph Builder"""
from collections import defaultdict
import json


class CallGraph:
    def __init__(self):
        self.calls = defaultdict(list)  # caller -> [(callee, count)]
        self.reverse = defaultdict(list)
        self.nodes = {}

    def add_call(self, caller, callee, addr=None):
        self.calls[caller].append((callee, addr))
        self.reverse[callee].append(caller)
        self.nodes[caller] = True
        self.nodes[callee] = True

    def build_from_events(self, events):
        for e in events:
            if e.get("type") == "call":
                bt = e.get("backtrace", [])
                callee = e.get("name", "?")
                if len(bt) >= 2:
                    caller = bt[1]
                    self.add_call(caller, callee, e.get("address"))

    def top_callers(self, n=20):
        counts = [(k, len(v)) for k, v in self.calls.items()]
        return sorted(counts, key=lambda x: -x[1])[:n]

    def to_dot(self):
        lines = ["digraph calls {", "  rankdir=LR;"]
        for caller, callees in self.calls.items():
            for callee, _ in callees:
                lines.append(f'  "{caller}" -> "{callee}";')
        lines.append("}")
        return "\n".join(lines)

    def stats(self):
        return {
            "nodes": len(self.nodes),
            "edges": sum(len(v) for v in self.calls.values()),
        }
