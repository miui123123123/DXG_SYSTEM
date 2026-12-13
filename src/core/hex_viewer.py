"""
Hex Viewer - IDA/010 Editor style hex view with navigation
"""
from rich.console import Console
from rich.text import Text
from rich.panel import Panel
from rich.prompt import Prompt
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui.theme import style

console = Console()


class HexViewer:
    def __init__(self, scanner, start_addr=0, bytes_per_line=16):
        self.scanner = scanner
        self.start = start_addr
        self.bpl = bytes_per_line
        self.rows = 20

    def render(self, addr=None):
        addr = addr if addr is not None else self.start
        size = self.rows * self.bpl
        data = self.scanner.read(addr, size)

        text = Text()
        for i in range(0, len(data), self.bpl):
            row_addr = addr + i
            chunk = data[i:i+self.bpl]

            # Address
            text.append(f"{row_addr:016x}  ", style=style("addr"))

            # Hex
            for j, b in enumerate(chunk):
                if j == self.bpl // 2:
                    text.append(" ")
                color = "white"
                if b == 0:
                    color = "grey30"
                elif b < 0x20:
                    color = "grey50"
                elif 0x20 <= b <= 0x7E:
                    color = "bright_cyan"
                elif b >= 0xC0:
                    color = "bright_red"
                else:
                    color = "bright_green"
                text.append(f"{b:02x} ", style=color)

            # Padding
            for _ in range(self.bpl - len(chunk)):
                text.append("   ", style="")

            # ASCII
            text.append(" │", style="grey50")
            for b in chunk:
                c = chr(b) if 0x20 <= b <= 0x7E else "."
                text.append(c, style="bright_white" if 0x20 <= b <= 0x7E else "grey30")
            text.append("│\n", style="grey50")

        return Panel(text, title=f"[{style('title')}]HEX VIEW @ 0x{addr:x}[/]",
                     border_style=style("border_focus"))

    def interactive(self):
        addr = self.start
        while True:
            console.print(self.render(addr))
            console.print(f"[{style('comment')}]Commands: [n]ext, [p]rev, [g]oto, [s]earch hex, [q]uit[/]")
            cmd = Prompt.ask(f"[{style('primary')}]hex>[/]", default="n").lower()

            if cmd == "n":
                addr += self.rows * self.bpl
            elif cmd == "p":
                addr = max(0, addr - self.rows * self.bpl)
            elif cmd == "g":
                target = Prompt.ask("Address (hex)")
                try:
                    addr = int(target, 16)
                except ValueError:
                    pass
            elif cmd == "s":
                pat = Prompt.ask("Hex pattern (e.g., 48 8B 05)")
                from core.sigmatch import SignatureMatcher
                sm = SignatureMatcher()
                pat_bytes = bytes(int(b, 16) for b in pat.split() if b != "??")
                data = self.scanner.read(addr, 1024*1024)
                idx = data.find(pat_bytes)
                if idx >= 0:
                    addr = addr + idx
                    console.print(f"[green]Found at 0x{addr:x}[/green]")
                else:
                    console.print("[red]Not found[/red]")
            elif cmd == "q":
                break
