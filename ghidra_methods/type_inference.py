"""
Type Inference - Reimplements Ghidra's type inference

Ghidra infers types from:
1. Instruction operands (byte/word/dword/qword)
2. Function call arguments
3. Return values
4. Field access patterns

Reference: ghidra/Features/Decompiler/src/main/java/ghidra/app/util/
"""
import re
from collections import defaultdict


class TypeInference:
    """Type inference engine"""

    # Size mapping
    SIZE_TYPES = {
        1: "uint8_t",
        2: "uint16_t",
        4: "uint32_t",
        8: "uint64_t",
    }

    def __init__(self):
        self.var_types = {}
        self.field_types = defaultdict(dict)

    def analyze(self, asm_lines):
        """Analyze assembly and infer types"""
        self.var_types = {}
        self.field_types = defaultdict(dict)

        for line in asm_lines:
            self._analyze_line(line)

        return {
            "variables": self.var_types,
            "struct_fields": dict(self.field_types),
        }

    def _analyze_line(self, line):
        """Extract type hints from one line"""
        # movzx eax, byte [addr] → 1-byte access
        m = re.search(r"movzx\s+\w+,\s*byte\s+\[([^\]]+)\]", line)
        if m:
            self._record_access(m.group(1), 1)
            return

        m = re.search(r"movzx\s+\w+,\s*word\s+\[([^\]]+)\]", line)
        if m:
            self._record_access(m.group(1), 2)
            return

        # mov eax, [addr] → 4-byte
        m = re.search(r"mov\s+e\w+,\s*\[([^\]]+)\]", line)
        if m:
            self._record_access(m.group(1), 4)
            return

        # mov rax, [addr] → 8-byte
        m = re.search(r"mov\s+r\w+,\s*\[([^\]]+)\]", line)
        if m:
            self._record_access(m.group(1), 8)
            return

        # movss → float
        if "movss" in line:
            m = re.search(r"\[([^\]]+)\]", line)
            if m:
                self._record_access(m.group(1), 4, "float")

        # movsd → double
        if "movsd" in line:
            m = re.search(r"\[([^\]]+)\]", line)
            if m:
                self._record_access(m.group(1), 8, "double")

    def _record_access(self, location, size, type_override=None):
        """Record a memory access"""
        # Parse [reg + offset]
        m = re.match(r"(r\w+)(?:\+([0-9a-fx]+))?(?:\-([0-9a-fx]+))?", location)
        if not m:
            return

        base = m.group(1)
        offset_str = m.group(2) or m.group(3)
        offset = 0
        if offset_str:
            try:
                offset = int(offset_str, 16) if "x" in offset_str else int(offset_str)
            except ValueError:
                pass

        type_name = type_override or self.SIZE_TYPES.get(size, "uint32_t")

        if offset == 0:
            self.var_types[base] = type_name
        else:
            self.field_types[base][offset] = type_name

    def generate_struct(self, base):
        """Generate struct definition for a base register"""
        fields = self.field_types.get(base, {})
        if not fields:
            return None

        lines = ["struct inferred {"]
        for offset in sorted(fields.keys()):
            type_name = fields[offset]
            lines.append(f"    {type_name:12s} field_{offset:x};  // +0x{offset:x}")
        lines.append("};")
        return "\n".join(lines)

    def stats(self):
        return {
            "variables": len(self.var_types),
            "structs": len(self.field_types),
        }
