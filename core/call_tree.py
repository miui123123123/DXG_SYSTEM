"""
Call Tree / Call Graph Builder
Takes Frida hook events and builds a tree
"""
import json
from collections import defaultdict
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class CallTreeNode:
    def __init__(self, name, addr=""):
        self.name = name
        self.addr = addr
        self.children = []
        self.count = 1
        self.parent = None

    def add_child(self, name, addr=""):
        for c in self.children:
            if c.name == name:
                c.count += 1
                return c
        node = CallTreeNode(name, addr)
        node.parent = self
        self.children.append(node)
        return node

    def to_dict(self):
        return {
            "name": self.name,
            "addr": self.addr,
            "count": self.count,
            "children": [c.to_dict() for c in self.children],
        }


class CallTreeBuilder:
    def __init__(self):
        self.roots = {}
        self.flat_calls = defaultdict(int)  # caller -> callee count
        self.functions = set()

    def build_from_hook_events(self, events):
        """Build call tree from Frida hook events"""
        for evt in events:
            if evt.get("type") != "call":
                continue
            name = evt.get("name", "unknown")
            addr = evt.get("address", "")
            bt = evt.get("backtrace", [])

            self.functions.add((name, addr))

            # Root = top of backtrace (or the function itself)
            root_name = bt[-1] if bt else name

            if root_name not in self.roots:
                self.roots[root_name] = CallTreeNode(root_name)

            # Walk down the backtrace
            node = self.roots[root_name]
            for frame in reversed(bt[:-1]):
                node = node.add_child(frame, "")
            node.add_child(name, addr)

            # Flat call graph
            if len(bt) >= 2:
                caller = bt[1]
                self.flat_calls[(caller, name)] += 1

        return self.roots

    def to_dict(self):
        return {
            "roots": {name: n.to_dict() for name, n in self.roots.items()},
            "flat_calls": [
                {"caller": k[0], "callee": k[1], "count": v}
                for k, v in self.flat_calls.items()
            ],
            "function_count": len(self.functions),
        }

    def export_dot(self, path):
        """Export as Graphviz DOT format"""
        lines = ["digraph CallGraph {",
                 '  rankdir=LR;',
                 '  node [shape=box, style=rounded];']
        for (caller, callee), count in self.flat_calls.items():
            lines.append(f'  "{caller}" -> "{callee}" [label="{count}"];')
        lines.append("}")
        path = Path(path)
        path.write_text("\n".join(lines), encoding="utf-8")
        return path

    def export_json(self, path):
        path = Path(path)
        path.write_text(json.dumps(self.to_dict(), indent=2, default=str),
                        encoding="utf-8")
        return path

    def export_mermaid(self, path):
        """Export as Mermaid diagram (markdown-renderable)"""
        lines = ["```mermaid", "graph LR"]
        for (caller, callee), count in list(self.flat_calls.items())[:500]:
            safe_caller = caller.replace(" ", "_").replace('"', "")
            safe_callee = callee.replace(" ", "_").replace('"', "")
            lines.append(f"  {safe_caller}-->|{count}| {safe_callee}")
        lines.append("```")
        path = Path(path)
        path.write_text("\n".join(lines), encoding="utf-8")
        return path
