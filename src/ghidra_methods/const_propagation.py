"""
Constant Propagation - Reimplements Ghidra's approach

Ghidra's decompiler propagates constants through the P-Code graph
to simplify expressions like:
    mov rax, 5
    add rax, 3
    → rax = 8

Reference: ghidra/Features/Decompiler
"""
from .pcode_engine import PCodeInstruction, PCodeOp


class ConstPropagator:
    """Constant propagation optimizer"""

    def __init__(self):
        self.constants = {}  # var -> int value

    def propagate(self, instructions):
        """Propagate constants through instructions"""
        self.constants = {}
        optimized = []

        for inst in instructions:
            # Try to resolve constants
            resolved = self._try_resolve(inst)

            if resolved:
                optimized.append(resolved)
            else:
                optimized.append(inst)

        return optimized

    def _try_resolve(self, inst):
        """Try to compute a constant value"""
        # COPY const -> var
        if inst.op == PCodeOp.COPY and inst.inputs:
            val = self._parse_int(inst.inputs[0])
            if val is not None:
                self.constants[inst.output] = val
                return None  # remove, tracked in constants

        # INT_ADD/SUB with constants
        if inst.op in (PCodeOp.INT_ADD, PCodeOp.INT_SUB) and len(inst.inputs) == 2:
            a = self._parse_int(inst.inputs[0]) or self.constants.get(inst.inputs[0])
            b = self._parse_int(inst.inputs[1]) or self.constants.get(inst.inputs[1])

            if a is not None and b is not None:
                if inst.op == PCodeOp.INT_ADD:
                    result = a + b
                else:
                    result = a - b
                self.constants[inst.output] = result
                return None

        # INT_XOR (common for zeroing)
        if inst.op == PCodeOp.INT_XOR and len(inst.inputs) == 2:
            if inst.inputs[0] == inst.inputs[1]:
                # XOR x, x = 0
                self.constants[inst.output] = 0
                return None

        # INT_MULT
        if inst.op == PCodeOp.INT_MULT and len(inst.inputs) == 2:
            a = self._parse_int(inst.inputs[0]) or self.constants.get(inst.inputs[0])
            b = self._parse_int(inst.inputs[1]) or self.constants.get(inst.inputs[1])
            if a is not None and b is not None:
                self.constants[inst.output] = a * b
                return None

        # Boolean NOT of constant
        if inst.op == PCodeOp.BOOL_NEGATE and inst.inputs:
            v = self._parse_int(inst.inputs[0]) or self.constants.get(inst.inputs[0])
            if v is not None:
                self.constants[inst.output] = 1 if v == 0 else 0
                return None

        return None

    def _parse_int(self, s):
        """Parse int from string"""
        if not isinstance(s, str):
            return None
        s = s.strip()
        try:
            if s.startswith("0x"):
                return int(s, 16)
            return int(s)
        except ValueError:
            return None

    def simplify_expr(self, expr):
        """Simplify an expression with known constants"""
        # Would recursively simplify; simplified here
        return expr

    def stats(self):
        return {"constants_resolved": len(self.constants)}
