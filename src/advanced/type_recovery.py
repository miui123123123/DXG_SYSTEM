"""
Type Recovery - Recover C types from assembly (IDA-level)
"""
import re
import struct


class TypeRecovery:
    """Infer variable types from disassembly patterns"""

    # Common patterns
    POINTER_SIZE = 8
    INT_SIZE = 4
    INT16_SIZE = 2
    INT8_SIZE = 1
    FLOAT_SIZE = 4
    DOUBLE_SIZE = 8

    def __init__(self):
        self.inferred = {}

    def analyze_function(self, asm_lines):
        """Analyze function to infer types"""
        var_types = {}
        args = []
        return_type = "void"

        for line in asm_lines:
            self._analyze_line(line, var_types)
            # Detect argument usage
            a = self._detect_arg(line)
            if a:
                args.append(a)

        # Infer return type from RAX usage
        return_type = self._infer_return_type(asm_lines)

        return {
            "args": self._dedupe_args(args),
            "return": return_type,
            "locals": var_types,
        }

    def _analyze_line(self, line, var_types):
        """Extract type hints from a line"""
        # Memory access patterns
        patterns = [
            # movzx eax, byte [rbp-X] → uint8_t
            (r"movzx\s+e?([a-z0-9]+),\s*byte\s*\[(r[a-z]+)-([0-9a-fx]+)\]", "uint8_t"),
            # movzx eax, word [rbp-X] → uint16_t
            (r"movzx\s+e?([a-z0-9]+),\s*word\s*\[(r[a-z]+)-([0-9a-fx]+)\]", "uint16_t"),
            # mov eax, [rbp-X] → uint32_t
            (r"mov\s+e?([a-z0-9]+),\s*\[(r[a-z]+)-([0-9a-fx]+)\]", "uint32_t"),
            # mov rax, [rbp-X] → uint64_t / pointer
            (r"mov\s*r?([a-z0-9]+),\s*\[(r[a-z]+)-([0-9a-fx]+)\]", "uint64_t"),
            # movsd → double
            (r"movsd\s+.*\[(r[a-z]+)-([0-9a-fx]+)\]", "double"),
            # movss → float
            (r"movss\s+.*\[(r[a-z]+)-([0-9a-fx]+)\]", "float"),
        ]

        for pattern, ctype in patterns:
            m = re.search(pattern, line)
            if m:
                offset = m.groups()[-1]
                var_types[f"var_{offset}"] = ctype

    def _detect_arg(self, line):
        """Detect function argument usage"""
        # Windows x64: RCX, RDX, R8, R9
        # Linux x64: RDI, RSI, RDX, RCX, R8, R9
        regs = ["rcx", "rdx", "r8", "r9", "rdi", "rsi"]
        for i, reg in enumerate(regs):
            if re.search(rf"\b{reg}\b", line):
                return f"arg{i}"
        return None

    def _infer_return_type(self, asm_lines):
        """Infer return type from RAX/EAX usage"""
        for line in reversed(asm_lines):
            if "ret" in line:
                continue
            if re.search(r"\b(al|ax|eax|rax)\b", line):
                if "movzx" in line and "byte" in line:
                    return "uint8_t"
                if "movsx" in line:
                    return "int"
                return "uint64_t"
            break
        return "void"

    def _dedupe_args(self, args):
        """Dedupe args by index"""
        seen = {}
        for a in args:
            idx = int(a[3:])
            if idx not in seen:
                seen[idx] = a
        return [seen[k] for k in sorted(seen.keys())]

    def infer_struct(self, asm_lines, base_reg="rcx"):
        """Infer struct layout from [base_reg + offset] accesses"""
        fields = {}
        for line in asm_lines:
            m = re.search(rf"\[{base_reg}\+([0-9a-fx]+)\]", line)
            if m:
                offset = int(m.group(1), 16) if "x" in m.group(1) else int(m.group(1))
                size = "uint64_t"
                if "byte" in line:
                    size = "uint8_t"
                elif "word" in line:
                    size = "uint16_t"
                elif re.search(r"\be[a-z]+\b", line):
                    size = "uint32_t"
                fields[offset] = size

        # Build struct
        struct_lines = ["struct inferred_t {"]
        for off in sorted(fields.keys()):
            struct_lines.append(f"    {fields[off]:12s} field_{off:x};  // +0x{off:x}")
        struct_lines.append("};")
        return "\n".join(struct_lines)
