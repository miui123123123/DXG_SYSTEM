"""
Live Graph - Real-time visualization of call/data flow
"""
import time
from collections import defaultdict


class LiveGraph:
    """Real-time graph engine"""

    def __init__(self):
        self.nodes = {}       # id -> {label, type, x, y}
        self.edges = defaultdict(int)  # (a,b) -> weight
        self.recent_nodes = []
        self.last_update = 0

    def add_event(self, event):
        """Add an event to the graph"""
        t = event.get("type")
        ts = event.get("ts", time.time())

        if t == "call":
            caller = event.get("caller", "root")
            callee = event.get("name", "?")
            self._add_edge(caller, callee)
            self.recent_nodes.append(callee)

        elif t == "api":
            dll = event.get("dll", "?")
            fn = event.get("fn", "?")
            self._add_edge(dll, fn)

        elif t == "click":
            vkey = event.get("vkey", 0)
            self._add_edge("user", f"vkey_{vkey}")

        # Cap recent
        if len(self.recent_nodes) > 1000:
            self.recent_nodes = self.recent_nodes[-500:]

        self.last_update = ts

    def _add_edge(self, a, b):
        if a not in self.nodes:
            self.nodes[a] = {"label": a, "type": "node"}
        if b not in self.nodes:
            self.nodes[b] = {"label": b, "type": "node"}
        self.edges[(a, b)] += 1

    def to_mermaid(self):
        """Export as Mermaid"""
        lines = ["```mermaid", "graph LR"]
        # Top edges only
        top = sorted(self.edges.items(), key=lambda x: -x[1])[:100]
        for (a, b), w in top:
            sa = a.replace(" ", "_").replace(":", "_").replace("!", "_")
            sb = b.replace(" ", "_").replace(":", "_").replace("!", "_")
            lines.append(f"  {sa}([{a[:30]}]) -->|{w}| {sb}([{b[:30]}])")
        lines.append("```")
        return "\n".join(lines)

    def to_dot(self):
        """Export as Graphviz DOT"""
        lines = ["digraph G {", "  rankdir=LR;"]
        for (a, b), w in self.edges.items():
            lines.append(f'  "{a}" -> "{b}" [label="{w}"];')
        lines.append("}")
        return "\n".join(lines)

    def stats(self):
        return {
            "nodes": len(self.nodes),
            "edges": len(self.edges),
            "recent_activity": len(self.recent_nodes),
        }
