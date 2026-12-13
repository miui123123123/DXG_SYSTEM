"""
Program Slicing - Reimplements Ghidra's data flow analysis
"""
from collections import defaultdict


class Slicer:
    """Data flow slicer"""

    def __init__(self):
        self.defs = defaultdict(list)  # var -> [(addr, value)]
        self.uses = defaultdict(list)  # var -> [(addr, op)]

    def add_instruction(self, inst):
        """Add a P-Code instruction to the slicer"""
        if inst.output:
            self.defs[inst.output].append({
                "addr": inst.address,
                "op": inst.op.value,
                "value": inst.inputs,
            })
        for inp in inst.inputs:
            self.uses[inp].append({
                "addr": inst.address,
                "op": inst.op.value,
            })

    def backward_slice(self, var, max_depth=100):
        """Compute backward slice for a variable"""
        visited = set()
        slice_insts = []
        queue = [(var, 0)]

        while queue:
            v, depth = queue.pop(0)
            if depth > max_depth or v in visited:
                continue
            visited.add(v)

            for defn in self.defs.get(v, []):
                slice_insts.append({
                    "var": v,
                    "depth": depth,
                    "**defn": defn,
                })
                # Add dependencies
                for inp in defn.get("value", []):
                    if inp not in visited:
                        queue.append((inp, depth + 1))

        return slice_insts

    def forward_slice(self, var, max_depth=100):
        """Compute forward slice"""
        visited = set()
        slice_insts = []
        queue = [(var, 0)]

        while queue:
            v, depth = queue.pop() if queue else (None, None)
            if v is None or depth > max_depth or v in visited:
                continue
            visited.add(v)

            for use in self.uses.get(v, []):
                slice_insts.append({
                    "var": v,
                    "depth": depth,
                    "**use": use,
                })

        return slice_insts

    def find_dependencies(self, var):
        """Find all dependencies of a variable"""
        deps = set()
        for defn in self.defs.get(var, []):
            for inp in defn.get("value", []):
                deps.add(inp)
        return list(deps)

    def stats(self):
        return {
            "definitions": sum(len(v) for v in self.defs.values()),
            "usages": sum(len(v) for v in self.uses.values()),
        }
