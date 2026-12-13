"""
HLIL/MLIL/LLIL - Binary Ninja style abstraction levels
"""
from pathlib import Path


class HLILView:
    """
    LLIL: Low Level IL - close to assembly
    MLIL: Medium Level IL - operations on variables
    HLIL: High Level IL - C-like
    """

    LEVELS = ["LLIL", "MLIL", "HLIL"]

    def __init__(self, disasm=None):
        self.disasm = disasm

    def from_assembly(self, asm_lines, level="LLIL"):
        """Convert assembly to selected IL level"""
        if level == "LLIL":
            return self._to_llil(asm_lines)
        elif level == "MLIL":
            return self._to_mlil(asm_lines)
        elif level == "HLIL":
            return self._to_hlil(asm_lines)
        return []

    def _to_llil(self, asm_lines):
        """Direct mapping from asm"""
        result = []
        for line in asm_lines:
            result.append(f"  {line}")
        return result

    def _to_mlil(self, asm_lines):
        """Simplify into variable operations"""
        result = []
        for line in asm_lines:
            line = line.strip()
            if not line:
                continue
            # Detect push/pop
            if line.startswith("push"):
                reg = line.split(None, 1)[1] if " " in line else "?"
                result.append(f"  STACK.push({reg})")
            elif line.startswith("pop"):
                reg = line.split(None, 1)[1] if " " in line else "?"
                result.append(f"  {reg} = STACK.pop()")
            elif line.startswith("mov"):
                parts = line.replace("mov", "").strip().split(",")
                if len(parts) == 2:
                    result.append(f"  {parts[0].strip()} = {parts[1].strip()}")
            elif line.startswith("add"):
                parts = line.replace("add", "").strip().split(",")
                if len(parts) == 2:
                    result.append(f"  {parts[0].strip()} += {parts[1].strip()}")
            elif line.startswith("sub"):
                parts = line.replace("sub", "").strip().split(",")
                if len(parts) == 2:
                    result.append(f"  {parts[0].strip()} -= {parts[1].strip()}")
            elif line.startswith("call"):
                target = line.split(None, 1)[1] if " " in line else "?"
                result.append(f"  call({target})")
            else:
                result.append(f"  // {line}")
        return result

    def _to_hlil(self, asm_lines):
        """Convert to C-like pseudo code"""
        result = ["void decompiled_function() {"]
        for line in asm_lines:
            line = line.strip()
            if not line:
                continue

            if line.startswith("push") or line.startswith("pop"):
                continue  # skip stack ops
            elif line.startswith("mov"):
                parts = line.replace("mov", "").strip().split(",")
                if len(parts) == 2:
                    result.append(f"    {parts[0].strip()} = {parts[1].strip()};")
            elif line.startswith("add"):
                parts = line.replace("add", "").strip().split(",")
                if len(parts) == 2:
                    result.append(f"    {parts[0].strip()} += {parts[1].strip()};")
            elif line.startswith("call"):
                target = line.split(None, 1)[1] if " " in line else "?"
                result.append(f"    {target}();")
            elif line.startswith("jmp") or line.startswith("j"):
                target = line.split(None, 1)[1] if " " in line else "?"
                result.append(f"    goto {target};")
            elif line.startswith("ret"):
                result.append("    return;")
            elif line.startswith("cmp"):
                parts = line.replace("cmp", "").strip().split(",")
                if len(parts) == 2:
                    result.append(f"    if ({parts[0].strip()} == {parts[1].strip()})")

        result.append("}")
        return result

    def display_all_levels(self, asm_lines):
        """Show all three levels side by side"""
        from rich.columns import Columns
        from rich.panel import Panel
        from rich.text import Text
        from ui.theme import style
        from rich.console import Console
        console = Console()

        panels = []
        for level in self.LEVELS:
            content = "\n".join(self.from_assembly(asm_lines, level))
            panels.append(Panel(content, title=f"[{style('title')}]{level}[/]",
                                border_style=style("border")))
        console.print(Columns(panels))
