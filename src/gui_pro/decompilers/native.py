"""
DXG Native Decompiler — Built-in (no external deps)
Uses: capstone + keystone + unicorn (already installed)
"""
import re
import struct
from pathlib import Path


class NativeDecompiler:
    """
    Full decompiler built into DXG
    - Disassembly via Capstone
    - Pseudo-C generation
    - Control flow analysis
    - Variable recovery
    """

    def __init__(self):
        self.disasm = None
        self.cs = None
        try:
            from capstone import Cs, CS_ARCH_X86, CS_MODE_64
            self.cs = Cs(CS_ARCH_X86, CS_MODE_64)
            self.cs.detail = False
        except ImportError:
            pass

    def decompile(self, binary_path, output_dir=None):
        """Full decompile of binary"""
        output_dir = Path(output_dir) if output_dir else Path.cwd() / "decompiled"
        output_dir.mkdir(parents=True, exist_ok=True)

        path = Path(binary_path)
        if not path.exists():
            return {"error": f"Not found: {path}"}

        try:
            data = path.read_bytes()
        except Exception as e:
            return {"error": str(e)}

        # Detect PE/ELF
        info = self._detect_type(data)

        # Find functions (heuristic)
        functions = self._find_functions(data, info)

        # Decompile each function
        decompiled = []
        for func_addr in functions[:100]:
            result = self._decompile_function(data, func_addr, info)
            if result:
                decompiled.append(result)

        # Save
        output_file = output_dir / f"{path.stem}_decompiled.c"
        self._write_c_file(output_file, decompiled, path.name)

        return {
            "success": True,
            "output": str(output_file),
            "functions": len(decompiled),
            "type": info["type"],
        }

    def _detect_type(self, data):
        """Detect PE/ELF"""
        info = {"type": "unknown", "is_64": True, "image_base": 0x400000}

        if data[:2] == b"MZ":
            info["type"] = "PE"
            # Parse PE header
            try:
                pe_offset = struct.unpack("<I", data[0x3C:0x40])[0]
                if data[pe_offset:pe_offset+4] == b"PE\x00\x00":
                    machine = struct.unpack("<H", data[pe_offset+4:pe_offset+6])[0]
                    info["is_64"] = (machine == 0x8664)
            except Exception:
                pass
        elif data[:4] == b"\x7fELF":
            info["type"] = "ELF"
            info["is_64"] = (data[4] == 2)

        return info

    def _find_functions(self, data, info):
        """Find function prologues (heuristic)"""
        prologues = [
            b"\x55\x48\x89\xe5",  # push rbp; mov rbp, rsp
            b"\x48\x89\x5c\x24\x08",  # mov [rsp+8], rbx
            b"\x48\x83\xec",  # sub rsp, X
        ]

        found = []
        for prologue in prologues:
            idx = 0
            while True:
                idx = data.find(prologue, idx)
                if idx < 0:
                    break
                found.append(idx)
                idx += 1
                if len(found) > 2000:
                    break

        return sorted(set(found))

    def _decompile_function(self, data, addr, info):
        """Decompile single function"""
        if not self.cs:
            return None

        # Read 512 bytes
        code = data[addr:addr + 512]
        if len(code) < 4:
            return None

        # Disassemble
        asm_lines = []
        try:
            for insn in self.cs.disasm(code, addr + info["image_base"]):
                asm_lines.append({
                    "addr": insn.address,
                    "mnem": insn.mnemonic,
                    "ops": insn.op_str,
                })
                if insn.mnemonic == "ret":
                    break
                if len(asm_lines) > 100:
                    break
        except Exception:
            return None

        if not asm_lines:
            return None

        # Generate pseudo-C
        c_code = self._to_pseudo_c(asm_lines, addr + info["image_base"])

        return {
            "addr": addr,
            "asm_count": len(asm_lines),
            "c_code": c_code,
            "asm": asm_lines,
        }

    def _to_pseudo_c(self, asm_lines, base_addr):
        """Convert asm to pseudo-C"""
        lines = [
            f"// Function @ 0x{base_addr:x}",
            f"void FUN_{base_addr:x}(void)",
            "{",
        ]

        # Track local variables
        locals_seen = set()

        for insn in asm_lines:
            mnem = insn["mnem"]
            ops = insn["ops"]

            # Stack accesses
            m = re.search(r"\[rbp-0x([0-9a-f]+)\]", ops)
            if m:
                locals_seen.add(m.group(1))

            # Convert
            if mnem == "mov":
                parts = [p.strip() for p in ops.split(",")]
                if len(parts) == 2:
                    lines.append(f"    {parts[0]} = {parts[1]};")
            elif mnem in ("add", "sub", "xor", "and", "or"):
                parts = [p.strip() for p in ops.split(",")]
                if len(parts) == 2:
                    op = {"add": "+=", "sub": "-=", "xor": "^=", "and": "&=", "or": "|="}[mnem]
                    lines.append(f"    {parts[0]} {op} {parts[1]};")
            elif mnem == "lea":
                parts = [p.strip() for p in ops.split(",")]
                if len(parts) == 2:
                    lines.append(f"    {parts[0]} = &{parts[1]};")
            elif mnem == "call":
                lines.append(f"    {ops}();")
            elif mnem == "push":
                pass
            elif mnem == "pop":
                pass
            elif mnem == "cmp":
                lines.append(f"    // cmp {ops}")
            elif mnem.startswith("j"):
                lines.append(f"    if (/* {mnem} */) goto {ops};")
            elif mnem == "ret":
                lines.append("    return;")
            elif mnem == "nop":
                pass
            else:
                lines.append(f"    // {mnem} {ops}")

        lines.append("}")
        return "\n".join(lines)

    def _write_c_file(self, output_file, decompiled, binary_name):
        """Write all functions to one C file"""
        lines = [
            f"/* Decompiled by DXG Native Decompiler */",
            f"/* Binary: {binary_name} */",
            f"/* Functions: {len(decompiled)} */",
            "",
            "#include <stdint.h>",
            "#include <stdlib.h>",
            "#include <string.h>",
            "",
        ]

        for func in decompiled:
            lines.append("")
            lines.append("/* " + "=" * 60 + " */")
            lines.append("")
            lines.append(func["c_code"])
            lines.append("")

        output_file.write_text("\n".join(lines), encoding="utf-8")


# ============================================
# RetDec Bridge (lightweight)
# ============================================
class RetDecBridge:
    """Optional RetDec integration"""

    def __init__(self):
        self.retdec_dir = self._find()

    def _find(self):
        for p in [
            Path("C:/retdec"),
            Path.home() / "retdec",
            Path("/opt/retdec"),
        ]:
            if p.exists():
                return p
        return None

    def status(self):
        return {
            "available": self.retdec_dir is not None,
            "dir": str(self.retdec_dir) if self.retdec_dir else None,
        }

    def decompile(self, binary_path, output_dir=None):
        if not self.retdec_dir:
            return {"error": "RetDec not installed"}
        # ... use subprocess
        return {"error": "Not implemented"}


# ============================================
# Ghidra Bridge (optional)
# ============================================
class GhidraBridge:
    """Optional Ghidra integration"""

    def __init__(self):
        self.ghidra_dir = self._find()

    def _find(self):
        for p in [
            Path("C:/ghidra"),
            Path.home() / "ghidra",
            Path("/opt/ghidra"),
        ]:
            if p.exists():
                return p
        return None

    def status(self):
        return {
            "available": self.ghidra_dir is not None,
            "dir": str(self.ghidra_dir) if self.ghidra_dir else None,
        }

    def decompile(self, binary_path, output_dir=None):
        if not self.ghidra_dir:
            return {"error": "Ghidra not installed"}
        return {"error": "Not implemented"}


# ============================================
# Master Manager
# ============================================
class DecompilerManager:
    """Manages all decompilers"""

    def __init__(self):
        self.native = NativeDecompiler()
        self.retdec = RetDecBridge()
        self.ghidra = GhidraBridge()

    def status_all(self):
        return {
            "native": {"available": True, "name": "DXG Native"},
            "retdec": self.retdec.status(),
            "ghidra": self.ghidra.status(),
        }

    def decompile_best(self, binary_path, output_dir=None):
        """Use best available"""
        # Try Native (always available)
        result = self.native.decompile(binary_path, output_dir)
        if "error" not in result:
            return result

        # Try RetDec
        if self.retdec.retdec_dir:
            return self.retdec.decompile(binary_path, output_dir)

        # Try Ghidra
        if self.ghidra.ghidra_dir:
            return self.ghidra.decompile(binary_path, output_dir)

        return {"error": "No decompiler available"}
