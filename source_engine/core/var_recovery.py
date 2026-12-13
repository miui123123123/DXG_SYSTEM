"""
Variable Recovery - Recover local variables and their scopes
يستعيد المتغيرات المحلية من stack frames
"""
import re
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Set


@dataclass
class Variable:
    """A recovered variable"""
    name: str
    kind: str  # "local", "arg", "global", "temp"
    location: str  # "rbp-X", "rcx", etc.
    offset: int = 0
    size: int = 8
    type_hint: str = "int"
    first_use: int = 0
    last_use: int = 0
    uses: int = 0
    defs: int = 0


class VariableRecovery:
    """Recover variables from assembly"""

    ARG_REGS = ["rcx", "rdx", "r8", "r9"]
    CALLEE_SAVED = ["rbx", "r12", "r13", "r14", "r15", "rbp"]

    # Size hints
    SIZE_HINTS = {
        "byte ptr": 1,
        "word ptr": 2,
        "dword ptr": 4,
        "qword ptr": 8,
    }

    TYPE_SIZES = {
        1: "uint8_t",
        2: "uint16_t",
        4: "uint32_t",
        8: "uint64_t",
    }

    def __init__(self):
        self.variables = {}

    def recover(self, instructions):
        """Recover variables from instruction list"""
        stack_vars = defaultdict(lambda: {"uses": 0, "defs": 0,
                                          "first": 0, "last": 0,
                                          "size": 8, "type": "int"})

        for idx, insn in enumerate(instructions):
            mnem = insn.get("mnem", "").lower()
            ops = insn.get("ops", "")

            # Stack accesses [rbp-X]
            for m in re.finditer(r"\[rbp-([0-9a-fx]+)\]", ops):
                offset_str = m.group(1)
                try:
                    offset = int(offset_str, 16) if "x" in offset_str else int(offset_str)
                except ValueError:
                    continue

                # Detect size
                size = 8
                for hint, sz in self.SIZE_HINTS.items():
                    if hint in ops:
                        size = sz
                        break

                var = stack_vars[offset]
                var["size"] = max(var["size"], size)

                # Is it a def or a use?
                if mnem in ("mov", "lea") and ops.startswith("[rbp-"):
                    # Writing to stack (probably via mov [rbp-X], reg)
                    var["defs"] += 1
                elif mnem in ("mov",) and ("[rbp-" in ops.split(",")[1] if "," in ops else False):
                    var["uses"] += 1
                else:
                    var["uses"] += 1

                if var["first"] == 0:
                    var["first"] = idx
                var["last"] = idx

        # Convert to Variable objects
        for offset, info in stack_vars.items():
            size = info["size"]
            type_hint = self.TYPE_SIZES.get(size, "int")

            var = Variable(
                name=f"local_{offset:x}",
                kind="local",
                location=f"rbp-0x{offset:x}",
                offset=-offset,
                size=size,
                type_hint=type_hint,
                first_use=info["first"],
                last_use=info["last"],
                uses=info["uses"],
                defs=info["defs"],
            )
            self.variables[var.name] = var

        # Recover arguments (from RCX, RDX, R8, R9)
        for i, reg in enumerate(self.ARG_REGS):
            # Check if reg used before being written
            is_arg = True
            for insn in instructions[:20]:  # first 20 instructions
                if insn.get("mnem") == "mov" and insn.get("ops", "").startswith(reg + ","):
                    is_arg = False
                    break

            if is_arg:
                var = Variable(
                    name=f"arg{i+1}",
                    kind="arg",
                    location=reg,
                    type_hint="uint64_t",
                )
                self.variables[var.name] = var

        return self.variables

    def suggest_names(self):
        """Suggest better names based on usage patterns"""
        for name, var in self.variables.items():
            if var.kind == "arg":
                continue

            # Based on size
            if var.size == 1:
                var.name = f"byte_{abs(var.offset):x}"
            elif var.size == 2:
                var.name = f"word_{abs(var.offset):x}"
            elif var.size == 4:
                var.name = f"dword_{abs(var.offset):x}"
            else:
                var.name = f"qword_{abs(var.offset):x}"

            # Based on usage
            if var.uses > 10 and var.defs == 0:
                var.name = f"const_{var.name}"
            elif var.defs > 5:
                var.name = f"state_{var.name}"

        return self.variables

    def to_c_declarations(self):
        """Generate C variable declarations"""
        lines = []
        for name, var in sorted(self.variables.items(),
                                 key=lambda x: x[1].offset):
            lines.append(f"    {var.type_hint:12s} {var.name};  // {var.location}")
        return lines

    def stats(self):
        kinds = defaultdict(int)
        for v in self.variables.values():
            kinds[v.kind] += 1
        return {
            "total": len(self.variables),
            "by_kind": dict(kinds),
        }
