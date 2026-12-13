"""
P-Code Engine - Reimplements Ghidra's P-Code IR

Ghidra's decompiler converts assembly to P-Code (an intermediate
representation), then optimizes it, then generates C code.

Reference: ghidra/Features/Decompiler/src/main/java/ghidra/app/decompiler/
"""
from enum import Enum
from dataclasses import dataclass, field
from typing import List, Optional


class PCodeOp(Enum):
    """P-Code operation types (from Ghidra)"""
    # Data movement
    COPY = "COPY"
    LOAD = "LOAD"
    STORE = "STORE"

    # Arithmetic
    INT_ADD = "INT_ADD"
    INT_SUB = "INT_SUB"
    INT_MULT = "INT_MULT"
    INT_DIV = "INT_DIV"
    INT_REM = "INT_REM"
    INT_NEGATE = "INT_NEGATE"
    INT_XOR = "INT_XOR"
    INT_AND = "INT_AND"
    INT_OR = "INT_OR"
    INT_LEFT = "INT_LEFT"
    INT_RIGHT = "INT_RIGHT"
    INT_SRIGHT = "INT_SRIGHT"

    # Comparisons
    INT_EQUAL = "INT_EQUAL"
    INT_NOTEQUAL = "INT_NOTEQUAL"
    INT_LESS = "INT_LESS"
    INT_SLESS = "INT_SLESS"
    INT_LESSEQUAL = "INT_LESSEQUAL"
    INT_SLESSEQUAL = "INT_SLESSEQUAL"
    INT_ZEXT = "INT_ZEXT"
    INT_SEXT = "INT_SEXT"

    # Float
    FLOAT_ADD = "FLOAT_ADD"
    FLOAT_SUB = "FLOAT_SUB"
    FLOAT_MULT = "FLOAT_MULT"
    FLOAT_DIV = "FLOAT_DIV"
    FLOAT_EQUAL = "FLOAT_EQUAL"
    FLOAT_LESS = "FLOAT_LESS"
    FLOAT_NEG = "FLOAT_NEG"

    # Control
    BRANCH = "BRANCH"
    CBRANCH = "CBRANCH"
    BRANCHIND = "BRANCHIND"
    CALL = "CALL"
    CALLIND = "CALLIND"
    RETURN = "RETURN"

    # Other
    BOOL_NEGATE = "BOOL_NEGATE"
    BOOL_XOR = "BOOL_XOR"
    BOOL_AND = "BOOL_AND"
    BOOL_OR = "BOOL_OR"
    CAST = "CAST"
    PIECE = "PIECE"
    SUBPIECE = "SUBPIECE"
    MULTIEQUAL = "MULTIEQUAL"
    INDIRECT = "INDIRECT"
    PTRADD = "PTRADD"
    PTRSUB = "PTRSUB"
    SEGMENTOP = "SEGMENTOP"


@dataclass
class PCodeInstruction:
    """A single P-Code instruction"""
    op: PCodeOp
    output: Optional[str] = None      # e.g. "v1"
    inputs: List[str] = field(default_factory=list)
    address: int = 0
    comment: str = ""


class PCodeEngine:
    """Convert assembly to P-Code (Ghidra-style)"""

    # x86 → P-Code mapping
    ASM_TO_PCODE = {
        "mov": PCodeOp.COPY,
        "lea": PCodeOp.PTRADD,
        "add": PCodeOp.INT_ADD,
        "sub": PCodeOp.INT_SUB,
        "imul": PCodeOp.INT_MULT,
        "idiv": PCodeOp.INT_DIV,
        "xor": PCodeOp.INT_XOR,
        "and": PCodeOp.INT_AND,
        "or": PCodeOp.INT_OR,
        "shl": PCodeOp.INT_LEFT,
        "shr": PCodeOp.INT_RIGHT,
        "sar": PCodeOp.INT_SRIGHT,
        "neg": PCodeOp.INT_NEGATE,
        "not": PCodeOp.BOOL_NEGATE,
        "cmp": PCodeOp.INT_EQUAL,  # simplified
        "test": PCodeOp.INT_AND,
        "jmp": PCodeOp.BRANCH,
        "je": PCodeOp.CBRANCH,
        "jne": PCodeOp.CBRANCH,
        "jz": PCodeOp.CBRANCH,
        "jnz": PCodeOp.CBRANCH,
        "call": PCodeOp.CALL,
        "ret": PCodeOp.RETURN,
        "push": PCodeOp.STORE,
        "pop": PCodeOp.LOAD,
    }

    def __init__(self):
        self.temp_counter = 0
        self.instructions = []

    def _new_temp(self):
        self.temp_counter += 1
        return f"v{self.temp_counter}"

    def convert_asm_line(self, line, addr=0):
        """Convert one assembly line to P-Code(s)"""
        line = line.strip()
        if not line or line.startswith(";"):
            return []

        # Parse "0xADDR:  mnem  operands"
        if ":" in line:
            parts = line.split(":", 1)
            try:
                addr = int(parts[0].strip(), 16)
            except ValueError:
                pass
            line = parts[1].strip()

        tokens = line.split(None, 1)
        if not tokens:
            return []

        mnem = tokens[0].lower()
        ops = tokens[1] if len(tokens) > 1 else ""
        operands = [o.strip() for o in ops.split(",")] if ops else []

        opcode = self.ASM_TO_PCODE.get(mnem)
        if not opcode:
            return []

        pcode_insts = []

        # MOV dest, src → COPY
        if mnem == "mov" and len(operands) == 2:
            pcode_insts.append(PCodeInstruction(
                op=PCodeOp.COPY,
                output=operands[0],
                inputs=[operands[1]],
                address=addr,
            ))

        # Arithmetic
        elif mnem in ("add", "sub", "imul", "xor", "and", "or"):
            if len(operands) == 2:
                temp = self._new_temp()
                pcode_insts.append(PCodeInstruction(
                    op=opcode,
                    output=temp,
                    inputs=[operands[0], operands[1]],
                    address=addr,
                ))
                pcode_insts.append(PCodeInstruction(
                    op=PCodeOp.COPY,
                    output=operands[0],
                    inputs=[temp],
                    address=addr,
                ))
            else:
                pcode_insts.append(PCodeInstruction(
                    op=opcode,
                    output=self._new_temp(),
                    inputs=[operands[0]],
                    address=addr,
                ))

        # JMP/CALL
        elif mnem in ("jmp", "call"):
            pcode_insts.append(PCodeInstruction(
                op=opcode,
                inputs=[operands[0]] if operands else [],
                address=addr,
            ))

        # Conditional jumps
        elif mnem.startswith("j"):
            pcode_insts.append(PCodeInstruction(
                op=PCodeOp.CBRANCH,
                output=f"condition_{mnem}",
                inputs=[operands[0]] if operands else [],
                address=addr,
            ))

        # RET
        elif mnem == "ret":
            pcode_insts.append(PCodeInstruction(
                op=PCodeOp.RETURN,
                address=addr,
            ))

        # PUSH/POP
        elif mnem == "push" and operands:
            pcode_insts.append(PCodeInstruction(
                op=PCodeOp.STORE,
                output="rsp",
                inputs=["rsp", operands[0]],
                address=addr,
            ))
        elif mnem == "pop" and operands:
            pcode_insts.append(PCodeInstruction(
                op=PCodeOp.LOAD,
                output=operands[0],
                inputs=["rsp"],
                address=addr,
            ))

        return pcode_insts

    def convert_function(self, asm_lines):
        """Convert a function's assembly to P-Code"""
        self.temp_counter = 0
        result = []
        for line in asm_lines:
            result.extend(self.convert_asm_line(line))
        self.instructions = result
        return result

    def to_text(self):
        """Convert to readable text"""
        lines = []
        for inst in self.instructions:
            if inst.op == PCodeOp.COPY:
                lines.append(f"{inst.output} = {inst.inputs[0] if inst.inputs else '?'}")
            elif inst.op == PCodeOp.STORE:
                lines.append(f"*{inst.output} = {inst.inputs[-1]}")
            elif inst.op == PCodeOp.LOAD:
                lines.append(f"{inst.output} = *{inst.inputs[0]}")
            elif inst.op in (PCodeOp.CALL, PCodeOp.BRANCH):
                target = inst.inputs[0] if inst.inputs else "?"
                lines.append(f"{inst.op.value} {target}")
            elif inst.op == PCodeOp.CBRANCH:
                target = inst.inputs[0] if inst.inputs else "?"
                lines.append(f"if ({inst.output}) goto {target}")
            elif inst.op == PCodeOp.RETURN:
                lines.append("return")
            else:
                out = f"{inst.output} = " if inst.output else ""
                inputs = ", ".join(inst.inputs) if inst.inputs else ""
                lines.append(f"{out}{inst.op.value} {inputs}")
        return lines

    def stats(self):
        return {"instructions": len(self.instructions)}
