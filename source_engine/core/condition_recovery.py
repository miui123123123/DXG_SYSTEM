"""
Condition Recovery - Recover if/else conditions from jumps
"""
from dataclasses import dataclass
from typing import List, Optional
import re


@dataclass
class Condition:
    op: str
    lhs: str
    rhs: str
    original_jump: str = ""
    inverted: bool = False


class ConditionRecovery:
    JUMP_OPS = {
        "je": ("==", False), "jz": ("==", False),
        "jne": ("!=", False), "jnz": ("!=", False),
        "jg": (">", False), "jge": (">=", False),
        "jl": ("<", False), "jle": ("<=", False),
        "ja": (">", False), "jae": (">=", False),
        "jb": ("<", False), "jbe": ("<=", False),
        "js": ("<", False), "jns": (">=", False),
    }

    def __init__(self):
        self.insn_re = re.compile(r"^(0x[0-9a-fA-F]+):\s+(\S+)\s*(.*)$")

    def recover(self, block_instructions, next_jump):
        if not block_instructions:
            return None

        cond = None
        for line in reversed(block_instructions):
            m = self.insn_re.match(line.strip())
            if not m:
                continue
            mnem = m.group(2).lower()
            ops = m.group(3).strip()

            if mnem == "cmp":
                parts = [p.strip() for p in ops.split(",")]
                if len(parts) == 2:
                    cond = {"type": "cmp", "lhs": parts[0], "rhs": parts[1]}
                break
            elif mnem == "test":
                parts = [p.strip() for p in ops.split(",")]
                if len(parts) == 2:
                    cond = {"type": "test", "lhs": parts[0], "rhs": parts[1]}
                break

        if not cond:
            return None

        jump_mnem = next_jump.lower() if next_jump else ""
        op_info = self.JUMP_OPS.get(jump_mnem)

        if op_info:
            op, inverted = op_info
            return Condition(op=op, lhs=cond["lhs"], rhs=cond["rhs"],
                            original_jump=jump_mnem, inverted=inverted)
        return None

    def to_c(self, cond: Condition) -> str:
        if not cond:
            return "/* condition */"
        op = cond.op
        if cond.inverted:
            inv = {"==": "!=", "!=": "==", "<": ">=", ">": "<=", "<=": ">", ">=": "<"}
            op = inv.get(op, op)
        return f"({cond.lhs} {op} {cond.rhs})"
