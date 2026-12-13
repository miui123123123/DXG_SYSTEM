"""
Disassembly View - IDA-style colored assembly
"""
import re
from rich.text import Text
from rich.console import Console
from .theme import style

console = Console()


class DisasmView:
    """Colored disassembly display"""

    # Instruction categories
    JUMPS = {"jmp", "je", "jne", "jz", "jnz", "jg", "jl", "jge", "jle",
             "ja", "jb", "jae", "jbe", "call", "ret", "loop"}
    ARITHM = {"add", "sub", "mul", "div", "imul", "idiv", "inc", "dec",
              "and", "or", "xor", "not", "shl", "shr", "sal", "sar"}
    MOVES = {"mov", "movzx", "movsx", "lea", "push", "pop", "xchg"}
    FLAGS = {"cmp", "test", "nop"}
    SYSTEM = {"syscall", "int", "cpuid", "rdtsc", "hlt", "leave", "enter"}

    def __init__(self):
        self.lines = []
        self.current_line = 0

    def colorize_asm(self, mnemonic, operands, address):
        """Colorize one instruction"""
        text = Text()
        text.append(f"0x{address:08x}  ", style=style("addr"))
        text.append(f"{mnemonic:<8} ", style=self._mnemonic_style(mnemonic))
        text.append(self._color_operands(operands), style="")
        return text

    def _mnemonic_style(self, mnem):
        if mnem in self.JUMPS:
            return style("keyword")
        if mnem in self.ARITHM:
            return style("primary")
        if mnem in self.MOVES:
            return style("success")
        if mnem in self.FLAGS:
            return style("accent")
        if mnem in self.SYSTEM:
            return style("danger")
        return style("fg")

    def _color_operands(self, operands):
        text = Text()
        # Split by commas
        parts = [p.strip() for p in operands.split(",")]
        for i, p in enumerate(parts):
            if i > 0:
                text.append(", ", style=style("fg_dim"))
            self._append_operand(text, p)
        return text

    def _append_operand(self, text, operand):
        # Highlight registers
        if re.match(r"^(r|e)[a-z]{2,3}$", operand) or operand in ("rax", "rbx", "rcx", "rdx",
                                                                   "rsi", "rdi", "rsp", "rbp",
                                                                   "al", "bl", "cl", "dl"):
            text.append(operand, style=style("register"))
        # Hex numbers
        elif re.match(r"^0x[0-9a-fA-F]+$", operand):
            text.append(operand, style=style("number"))
        # [memory]
        elif operand.startswith("[") or "+" in operand or "*" in operand:
            text.append(operand, style=style("info"))
        # Everything else
        else:
            text.append(operand, style=style("fg"))

    def display(self, asm_lines, title="Disassembly"):
        """Display assembly lines in a panel"""
        from rich.panel import Panel
        content = Text()
        for i, line in enumerate(asm_lines):
            if ":" in line and "  " in line:
                # Parse "0xADDR:  mnem  ops"
                try:
                    addr_part, rest = line.split(":", 1)
                    addr = int(addr_part.strip(), 16)
                    parts = rest.strip().split(None, 1)
                    mnem = parts[0] if parts else ""
                    ops = parts[1] if len(parts) > 1 else ""
                    content.append(self.colorize_asm(mnem, ops, addr))
                    content.append("\n")
                except Exception:
                    content.append(line + "\n", style=style("fg_dim"))
            else:
                content.append(line + "\n", style=style("fg_dim"))
        return Panel(content, title=f"[{style('title')}]{title}[/]",
                     border_style=style("border_focus"))
