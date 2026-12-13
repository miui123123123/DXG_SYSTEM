"""
DFG Recovery - Data Flow Graph
يبني رسم بياني لتدفق البيانات
"""
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Set, Optional


@dataclass
class DataNode:
    """Node in data flow graph"""
    id: str
    kind: str  # "def", "use", "op"
    value: str = ""
    uses: List[str] = field(default_factory=list)
    defs: List[str] = field(default_factory=list)
    instruction_idx: int = 0


class DataFlowGraph:
    """Data Flow Graph"""

    def __init__(self):
        self.nodes = {}
        self.edges = []  # (from_id, to_id, kind)
        self.var_defs = defaultdict(list)
        self.var_uses = defaultdict(list)

    def add_def(self, var, at_instruction, value=""):
        node_id = f"def_{var}_{at_instruction}"
        self.nodes[node_id] = DataNode(
            id=node_id,
            kind="def",
            value=value,
            instruction_idx=at_instruction,
        )
        self.var_defs[var].append(node_id)
        return node_id

    def add_use(self, var, at_instruction):
        node_id = f"use_{var}_{at_instruction}"
        self.nodes[node_id] = DataNode(
            id=node_id,
            kind="use",
            value=var,
            instruction_idx=at_instruction,
        )
        self.var_uses[var].append(node_id)
        return node_id

    def connect_def_use(self, def_id, use_id):
        self.edges.append((def_id, use_id, "flows_to"))

    def build_from_ssa(self, ssa_instructions):
        """Build DFG from SSA instructions"""
        for idx, insn in enumerate(ssa_instructions):
            dest = insn.get("ssa_dest")
            srcs = insn.get("ssa_src", [])

            if dest:
                def_id = self.add_def(dest, idx, insn.get("mnem", ""))
                # Connect each src to this def
                for src in srcs:
                    if src:
                        use_id = self.add_use(src, idx)
                        self.connect_def_use(use_id, def_id)

        return self

    def get_dependencies(self, var):
        """Get all variables that affect a variable"""
        deps = set()
        queue = [var]
        visited = set()

        while queue:
            v = queue.pop(0)
            if v in visited:
                continue
            visited.add(v)

            for def_id in self.var_defs.get(v, []):
                node = self.nodes.get(def_id)
                if not node:
                    continue
                for (from_id, to_id, kind) in self.edges:
                    if to_id == def_id:
                        from_node = self.nodes.get(from_id)
                        if from_node:
                            dep_var = from_node.value
                            deps.add(dep_var)
                            queue.append(dep_var)

        return list(deps)

    def slice_forward(self, var):
        """Forward slice: what depends on var"""
        affected = set()
        queue = [var]
        visited = set()

        while queue:
            v = queue.pop(0)
            if v in visited:
                continue
            visited.add(v)

            for def_id in self.var_defs.get(v, []):
                for (from_id, to_id, kind) in self.edges:
                    if from_id == def_id:
                        to_node = self.nodes.get(to_id)
                        if to_node:
                            dep_var = to_node.value
                            affected.add(dep_var)
                            queue.append(dep_var)

        return list(affected)

    def stats(self):
        return {
            "nodes": len(self.nodes),
            "edges": len(self.edges),
            "variables": len(self.var_defs),
        }
