"""
Live Graph Builder - Real-time relationship graph
"""
import json
from collections import defaultdict


class LiveGraphBuilder:
    """Builds a live relationship graph"""

    def __init__(self, quantum_state):
        self.state = quantum_state
        self.nodes = {}  # id -> info
        self.edges = defaultdict(int)  # (from, to) -> weight

    def rebuild(self):
        """Rebuild graph from current state"""
        self.nodes = {}
        self.edges = defaultdict(int)

        # Function nodes
        for func, count in self.state.functions_called.items():
            self.nodes[func] = {
                "type": "function",
                "call_count": count,
                "heat": self.state.heat_scores.get(func, 0),
            }

        # API nodes
        for api, count in self.state.api_calls.items():
            self.nodes[api] = {"type": "api", "call_count": count}

        # Click nodes
        for vkey, funcs in self.state.click_to_func.items():
            click_id = f"vkey:{vkey}"
            self.nodes[click_id] = {"type": "click", "vkey": vkey}
            for f in set(funcs):
                self.edges[(click_id, f)] += 1

        # Function→Function edges (from call sequences)
        recent = self.state.functions_recent
        for i in range(len(recent) - 1):
            a = recent[i]["name"]
            b = recent[i+1]["name"]
            if a != b:
                self.edges[(a, b)] += 1

        return self.report()

    def to_dot(self, path):
        """Export as Graphviz"""
        lines = ["digraph LiveGraph {",
                 "  rankdir=LR;",
                 "  node [shape=box, style=\"rounded,filled\"];"]
        for nid, info in self.nodes.items():
            color = {
                "function": "lightblue",
                "api": "lightgreen",
                "click": "lightyellow",
            }.get(info["type"], "white")
            label = nid.replace('"', "").replace("\\", "/")[:40]
            lines.append(f'  "{nid}" [label="{label}", fillcolor="{color}"];')
        for (a, b), w in self.edges.items():
            lines.append(f'  "{a}" -> "{b}" [label="{w}"];')
        lines.append("}")
        from pathlib import Path
        Path(path).write_text("\n".join(lines), encoding="utf-8")
        return path

    def to_mermaid(self, path):
        """Mermaid format"""
        lines = ["```mermaid", "graph LR"]
        for (a, b), w in list(self.edges.items())[:200]:
            sa = a.replace(" ", "_").replace(":", "_").replace("!", "_")[:30]
            sb = b.replace(" ", "_").replace(":", "_").replace("!", "_")[:30]
            lines.append(f"  {sa}([{a[:20]}]) -->|{w}| {sb}([{b[:20]}])")
        lines.append("```")
        from pathlib import Path
        Path(path).write_text("\n".join(lines), encoding="utf-8")
        return path

    def to_json(self, path):
        from pathlib import Path
        Path(path).write_text(json.dumps({
            "nodes": [{"id": k, **v} for k, v in self.nodes.items()],
            "edges": [{"from": a, "to": b, "weight": w}
                      for (a, b), w in self.edges.items()],
        }, indent=2), encoding="utf-8")
        return path

    def report(self):
        return {
            "nodes": len(self.nodes),
            "edges": len(self.edges),
            "top_edges": sorted(self.edges.items(), key=lambda x: -x[1])[:20],
        }
