"""
Graph View - IDA-style function call graphs and CFG
"""
import json
from pathlib import Path


class GraphView:
    def __init__(self):
        self.nodes = {}  # id -> {label, type, ...}
        self.edges = []  # [(from, to, label)]

    def add_node(self, nid, label, kind="function", color="cyan"):
        self.nodes[nid] = {"label": label, "kind": kind, "color": color}

    def add_edge(self, from_id, to_id, label=""):
        self.edges.append((from_id, to_id, label))

    def build_call_graph(self, functions, calls):
        """Build call graph from functions + calls"""
        for f in functions:
            nid = f.get("addr", f.get("name"))
            self.add_node(nid, f.get("name", "?"), "function")
        for c in calls:
            self.add_edge(c.get("caller"), c.get("callee"), str(c.get("count", "")))

    def export_dot(self, path):
        """Graphviz DOT"""
        lines = ["digraph G {", '  rankdir=LR;',
                 '  node [shape=box, style="rounded,filled", fontname="Consolas"];']
        for nid, node in self.nodes.items():
            color = {"function": "lightblue", "class": "lightyellow", "lib": "lightgreen"}.get(node["kind"], "white")
            label = node["label"].replace('"', '\\"')
            lines.append(f'  "{nid}" [label="{label}", fillcolor="{color}"];')
        for f, t, l in self.edges:
            if l:
                lines.append(f'  "{f}" -> "{t}" [label="{l}"];')
            else:
                lines.append(f'  "{f}" -> "{t}";')
        lines.append("}")
        Path(path).write_text("\n".join(lines), encoding="utf-8")
        return path

    def export_mermaid(self, path):
        """Mermaid diagram for markdown"""
        lines = ["```mermaid", "graph LR"]
        for nid, node in self.nodes.items():
            safe_id = str(nid).replace(" ", "_").replace(":", "_").replace("0x", "x")
            safe_label = node["label"].replace('"', "").replace("(", "").replace(")", "")
            shape = {"function": f"{safe_id}[{safe_label}]",
                     "class": f"{safe_id}(({safe_label}))"}.get(node["kind"], f"{safe_id}[{safe_label}]")
            lines.append(f"  {shape}")
        for f, t, l in self.edges:
            sf = str(f).replace(" ", "_").replace(":", "_").replace("0x", "x")
            st = str(t).replace(" ", "_").replace(":", "_").replace("0x", "x")
            if l:
                lines.append(f"  {sf} -->|{l}| {st}")
            else:
                lines.append(f"  {sf} --> {st}")
        lines.append("```")
        Path(path).write_text("\n".join(lines), encoding="utf-8")
        return path

    def export_json(self, path):
        Path(path).write_text(json.dumps({
            "nodes": [{"id": k, **v} for k, v in self.nodes.items()],
            "edges": [{"from": f, "to": t, "label": l} for f, t, l in self.edges],
        }, indent=2), encoding="utf-8")
        return path
