"""
Decompiler Pro - Advanced C reconstruction
"""
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class DecompilerPro:
    """Enhanced decompiler with type recovery"""

    def __init__(self, disasm=None):
        self.disasm = disasm

    def decompile_function(self, code_bytes, base_addr, name="func"):
        """Full decompilation of a function"""
        if not self.disasm:
            return {"error": "No disassembler"}

        asm = self.disasm.disasm(code_bytes, base_addr, count=500)

        # Parse assembly
        instructions = self._parse_asm(asm)

        # Detect function structure
        locals_ = self._detect_locals(instructions)
        calls = self._detect_calls(instructions)
        branches = self._detect_branches(instructions)
        loops = self._detect_loops(instructions, branches)

        # Build pseudo-C
        pseudo = self._build_pseudo(
            name, instructions, locals_, calls, branches, loops
        )

        return {
            "name": name,
            "addr": hex(base_addr),
            "instructions": len(instructions),
            "locals": locals_,
            "calls": calls,
            "branches": len(branches),
            "loops": len(loops),
            "source": pseudo,
        }

    def _parse_asm(self, asm_lines):
        parsed = []
        for line in asm_lines:
            m = re.match(r"(0x[0-9a-f]+):\s+(\S+)\s*(.*)", line)
            if m:
                parsed.append({
                    "addr": int(m.group(1), 16),
                    "mnem": m.group(2).lower(),
                    "ops": m.group(3).strip(),
                })
        return parsed

    def _detect_locals(self, instrs):
        """Find locals (rbp-based accesses)"""
        locals_ = {}
        for i in instrs:
            m = re.search(r"\[rbp-([0-9a-fx]+)\]", i["ops"])
            if m:
                offset = int(m.group(1), 16) if "x" in m.group(1) else int(m.group(1))
                if offset not in locals_:
                    locals_[offset] = "uint64_t"
        return locals_

    def _detect_calls(self, instrs):
        calls = []
        for i in instrs:
            if i["mnem"] == "call":
                calls.append({
                    "addr": hex(i["addr"]),
                    "target": i["ops"],
                })
        return calls

    def _detect_branches(self, instrs):
        branches = []
        for i in instrs:
            if i["mnem"].startswith("j"):
                branches.append({
                    "addr": hex(i["addr"]),
                    "type": i["mnem"],
                    "target": i["ops"],
                })
        return branches

    def _detect_loops(self, instrs, branches):
        """Detect backward jumps = loops"""
        loops = []
        for b in branches:
            try:
                target = int(b["target"], 16) if b["target"].startswith("0x") else int(b["target"])
                addr = int(b["addr"], 16)
                if target < addr:
                    loops.append({
                        "start": hex(target),
                        "end": b["addr"],
                    })
            except (ValueError, TypeError):
                pass
        return loops

    def _build_pseudo(self, name, instrs, locals_, calls, branches, loops):
        """Build pseudo-C code"""
        lines = [
            f"// Function: {name}",
            f"// Instructions: {len(instrs)}",
            "",
            f"int {name}(",
        ]

        # Args (heuristic)
        args = ["void"]
        if calls:
            args = ["int argc", "char** argv"]
        lines.append("    " + ",\n    ".join(args))
        lines.append(") {")

        # Locals
        if locals_:
            lines.append("    // === Locals ===")
            for off, ctype in sorted(locals_.items()):
                lines.append(f"    {ctype} var_{off:x};  // [rbp-{off:x}]")
            lines.append("")

        # Body
        lines.append("    // === Body ===")
        for i in instrs:
            if i["mnem"] == "call":
                lines.append(f"    {i['ops']}();  // call")
            elif i["mnem"].startswith("j"):
                lines.append(f"    goto {i['ops']};  // {i['mnem']}")
            elif i["mnem"] == "ret":
                lines.append("    return 0;")
            elif i["mnem"] == "mov":
                parts = i["ops"].split(",")
                if len(parts) == 2:
                    lines.append(f"    {parts[0].strip()} = {parts[1].strip()};")
            elif i["mnem"] in ("add", "sub"):
                parts = i["ops"].split(",")
                if len(parts) == 2:
                    op = "+=" if i["mnem"] == "add" else "-="
                    lines.append(f"    {parts[0].strip()} {op} {parts[1].strip()};")

        lines.append("}")
        return "\n".join(lines)

    def save(self, result, output_dir=None):
        output_dir = Path(output_dir) if output_dir else DXG_ROOT / "decompiled"
        output_dir.mkdir(parents=True, exist_ok=True)
        out = output_dir / f"{result['name']}_{result['addr']}.c"
        out.write_text(result["source"], encoding="utf-8")
        return out
