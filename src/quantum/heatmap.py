"""
Code Heatmap - Shows which functions are "hot" (used a lot)
Like a heatmap of execution
"""
from rich.text import Text
from rich.panel import Panel
from rich.console import Console
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui.theme import style


class Heatmap:
    def __init__(self, quantum_state):
        self.state = quantum_state
        self.console = Console()

    def render(self, top_n=40):
        """Render heatmap as colored bars"""
        heat = self.state.top_hot_functions(top_n)
        if not heat:
            return Panel("[dim]No heat data yet[/dim]", title="HEATMAP")

        max_val = heat[0][1] if heat else 1.0

        text = Text()
        for name, score in heat:
            pct = score / max_val
            bar_len = int(pct * 40)
            bar = "█" * bar_len + "░" * (40 - bar_len)

            # Color by intensity
            if pct > 0.8:
                color = "bright_red"
            elif pct > 0.6:
                color = "bright_yellow"
            elif pct > 0.4:
                color = "bright_green"
            elif pct > 0.2:
                color = "bright_cyan"
            else:
                color = "bright_blue"

            text.append(f"{name[:40]:<40} ", style=style("fg"))
            text.append(bar, style=color)
            text.append(f"  {score:>8.2f}\n", style=style("fg_dim"))

        return Panel(text, title=f"[{style('title')}]🔥 HEATMAP (Top {top_n})[/]",
                     border_style=style("border_focus"))

    def render_memory(self, top_n=40):
        """Memory access heatmap"""
        reads = self.state.memory_reads
        writes = self.state.memory_writes
        if not reads and not writes:
            return Panel("[dim]No memory data[/dim]", title="MEMORY HEATMAP")

        combined = {}
        for addr, c in reads.items():
            combined[addr] = combined.get(addr, 0) + c
        for addr, c in writes.items():
            combined[addr] = combined.get(addr, 0) + c * 3  # writes more important

        top = sorted(combined.items(), key=lambda x: -x[1])[:top_n]
        max_val = top[0][1] if top else 1

        text = Text()
        for addr, score in top:
            pct = score / max_val
            bar_len = int(pct * 30)
            bar = "█" * bar_len + "░" * (30 - bar_len)

            w = writes.get(addr, 0)
            r = reads.get(addr, 0)

            text.append(f"0x{addr:016x} ", style=style("addr"))
            text.append(f"{bar} ", style="bright_red" if pct > 0.7 else "bright_yellow")
            text.append(f"R:{r} W:{w}\n", style=style("fg_dim"))

        return Panel(text, title=f"[{style('title')}]🔥 MEMORY HEAT[/]",
                     border_style=style("border_focus"))
