"""
SSA Transform - Static Single Assignment
يحول المتغيرات لصيغة SSA (كل متغير يُعرَّف مرة واحدة)
"""
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Set


@dataclass
class SSAValue:
    """A single SSA value"""
    name: str
    original: str
    version: int
    defined_at: int  # instruction index
    uses: List[int] = field(default_factory=list)  # instruction indices


class SSATransformer:
    """Transform code to SSA form"""

    def __init__(self):
        self.versions = defaultdict(int)  # var → counter
        self.values = {}  # SSA name → SSAValue

    def new_version(self, var):
        """Create a new version of a variable"""
        self.versions[var] += 1
        return f"{var}_{self.versions[var]}"

    def transform(self, instructions):
        """
        Transform instructions to SSA form
        instructions: list of dicts with 'mnem', 'ops'
        """
        ssa_instructions = []
        current_values = {}  # var → current SSA name

        for idx, insn in enumerate(instructions):
            mnem = insn.get("mnem", "").lower()
            ops = insn.get("ops", "")
            parts = [p.strip() for p in ops.split(",")]

            new_insn = dict(insn)
            new_insn["ssa_idx"] = idx

            # Handle writes
            if mnem in ("mov", "lea", "add", "sub", "xor", "and", "or",
                       "shl", "shr", "imul", "inc", "dec") and parts:
                dest = parts[0]

                if mnem in ("add", "sub", "xor", "and", "or", "shl", "shr", "imul", "inc", "dec"):
                    # Read-modify-write
                    if dest in current_values:
                        old_version = current_values[dest]
                    else:
                        old_version = dest

                    # Create new version
                    new_version = self.new_version(dest)
                    current_values[dest] = new_version

                    # Track SSA value
                    self.values[new_version] = SSAValue(
                        name=new_version,
                        original=dest,
                        version=self.versions[dest],
                        defined_at=idx,
                    )

                    new_insn["ssa_dest"] = new_version
                    new_insn["ssa_src"] = [old_version] + parts[1:]
                    new_insn["is_rmw"] = True

                else:
                    # Simple assignment
                    new_version = self.new_version(dest)
                    current_values[dest] = new_version

                    self.values[new_version] = SSAValue(
                        name=new_version,
                        original=dest,
                        version=self.versions[dest],
                        defined_at=idx,
                    )

                    new_insn["ssa_dest"] = new_version
                    new_insn["ssa_src"] = parts[1:]

            else:
                # Reads only
                new_insn["ssa_dest"] = None
                new_insn["ssa_src"] = [
                    current_values.get(p, p) for p in parts
                ]

            ssa_instructions.append(new_insn)

        return ssa_instructions, current_values

    def to_text(self, ssa_instructions):
        """Convert SSA instructions to text"""
        lines = []
        for insn in ssa_instructions:
            mnem = insn.get("mnem", "?")
            dest = insn.get("ssa_dest")
            srcs = insn.get("ssa_src", [])
            src_str = ", ".join(srcs)

            if dest:
                if insn.get("is_rmw"):
                    lines.append(f"{dest} = {dest} {mnem} {src_str}")
                else:
                    lines.append(f"{dest} = {mnem} {src_str}")
            else:
                lines.append(f"{mnem} {src_str}")

        return lines

    def stats(self):
        return {
            "ssa_values": len(self.values),
            "variables": len(self.versions),
        }
