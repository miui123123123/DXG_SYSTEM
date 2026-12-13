"""
P-Code View - Ghidra style intermediate representation
"""
from pathlib import Path


class PCodeView:
    """Convert assembly to P-Code-like IR"""

    def __init__(self):
        self.lines = []

    def from_asm(self, asm_lines):
        """Convert x86 asm to p-code style operations"""
        self.lines = []
        for line in asm_lines:
            line = line.strip()
            if not line:
                continue
            # Format: address:  mnem  operands
            if ":" in line:
                try:
                    addr_part, rest = line.split(":", 1)
                    addr = addr_part.strip()
                    parts = rest.strip().split(None, 1)
                    mnem = parts[0] if parts else ""
                    ops = parts[1] if len(parts) > 1 else ""
                    pcode = self._to_pcode(mnem, ops)
                    if pcode:
                        for p in pcode:
                            self.lines.append(f"{addr:>14}  {p}")
                except Exception:
                    pass
        return self.lines

    def _to_pcode(self, mnem, ops):
        """Convert one instruction to P-Code ops"""
        parts = [p.strip() for p in ops.split(",")] if ops else []
        out = []

        if mnem == "mov" and len(parts) == 2:
            dst, src = parts
            out.append(f"{dst} = {src}")
        elif mnem in ("add", "sub", "and", "or", "xor") and len(parts) == 2:
            dst, src = parts
            op = {"add": "+", "sub": "-", "and": "&", "or": "|", "xor": "^"}[mnem]
            out.append(f"{dst} = {dst} {op} {src}")
        elif mnem == "inc" and parts:
            out.append(f"{parts[0]} = {parts[0]} + 1")
        elif mnem == "dec" and parts:
            out.append(f"{parts[0]} = {parts[0]} - 1")
        elif mnem == "lea" and len(parts) == 2:
            out.append(f"{parts[0]} = &{parts[1]}")
        elif mnem == "push" and parts:
            out.append(f"push({parts[0]})")
        elif mnem == "pop" and parts:
            out.append(f"{parts[0]} = pop()")
        elif mnem == "call" and parts:
            out.append(f"call({parts[0]})")
        elif mnem == "ret":
            out.append("return")
        elif mnem in ("jmp", "je", "jne", "jz", "jnz", "jg", "jl") and parts:
            cond = {"jmp": "goto", "je": "if == goto", "jne": "if != goto",
                    "jz": "if zero goto", "jnz": "if !zero goto",
                    "jg": "if > goto", "jl": "if < goto"}[mnem]
            out.append(f"{cond} {parts[0]}")
        elif mnem == "cmp" and len(parts) == 2:
            out.append(f"tmp = {parts[0]} - {parts[1]}")
        elif mnem == "nop":
            out.append("nop")
        else:
            out.append(f"{mnem} {ops}")
        return out

    def to_text(self):
        return "\n".join(self.lines)
