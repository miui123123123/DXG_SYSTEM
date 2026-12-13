#!/usr/bin/env python3
"""
GameReaper DXG v10.0 - Ultimate Reverse Engineering Suite
"""
import os
import sys
import time
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_DIR / "libs"))
sys.path.insert(0, str(APP_DIR / "src"))

try:
    from rich.console import Console
    from rich.panel import Panel
    from rich.table import Table
    from rich.prompt import Prompt, Confirm
    from rich.progress import Progress
except ImportError:
    print("[!] rich not installed. Run: pip install rich")
    sys.exit(1)

# Core engines
from core.scanner import MemoryScanner
from core.sigmatch import SignatureMatcher
from core.ai_engine import AIEngine
from core.symbolizer import Symbolizer
from core.disasm import Disassembler
from core.frida_engine import FridaEngine
from export.exporter import Exporter
from export.report_gen import generate_report
from utils.paths import DXG_ROOT

console = Console()


class DXG:
    """Main DXG class - hooks all extensions"""

    def __init__(self):
        self.pid = None
        self.proc_name = None
        self.proc_exe = None
        self.prepared_exe = None
        self.prepared_folder = None

        self.scanner = None
        self.sig = SignatureMatcher()
        self.ai = AIEngine()
        self.sym = Symbolizer()
        self.dis = Disassembler()
        self.frida = FridaEngine(on_message=self._on_frida)
        self.export = Exporter()

        self.hook_events = []
        self.click_log = []
        self.ai_patterns = []
        self.symbols = []

        self._start_time = time.time()
        self._bps = []

    def _on_frida(self, msg, data):
        if msg.get("type") == "call":
            self.hook_events.append(msg)
            if len(self.hook_events) % 20 == 0:
                console.print(f"[cyan]→ {len(self.hook_events)} calls[/cyan]")
        elif msg.get("type") == "click":
            self.click_log.append(msg)
        elif msg.get("type") == "api":
            pass  # Quiet by default

    def list_processes(self):
        try:
            import psutil
            procs = []
            for p in psutil.process_iter(["pid", "name", "exe"]):
                procs.append((p.info["pid"], p.info["name"] or "?", p.info["exe"] or ""))
            return sorted(procs, key=lambda x: x[1].lower())
        except ImportError:
            console.print("[red]psutil missing[/red]")
            return []

    def pick(self):
        procs = self.list_processes()
        if not procs:
            return False
        t = Table(title="Running Processes")
        t.add_column("#", style="cyan")
        t.add_column("PID", style="green")
        t.add_column("Name", style="magenta")
        t.add_column("Path", overflow="fold")
        for i, (pid, name, exe) in enumerate(procs[:120]):
            t.add_row(str(i), str(pid), name, exe[:80])
        console.print(t)
        idx = Prompt.ask("[bold green]Index (or 'q')[/bold green]", default="q")
        if idx.lower() == "q":
            return False
        try:
            pid, name, exe = procs[int(idx)]
            self.pid = pid
            self.proc_name = name
            self.proc_exe = exe
            console.print(f"[green][+] {name} (PID {pid})[/green]")
            return True
        except Exception as e:
            console.print(f"[red]{e}[/red]")
            return False

    def attach(self):
        try:
            self.scanner = MemoryScanner(self.pid)
            self.scanner.open()
            console.print("[green][+] Memory handle OK[/green]")
            return True
        except Exception as e:
            console.print(f"[red]Attach error: {e}[/red]")
            return False

    # ============ BASIC COMMANDS ============
    def cmd_scan(self):
        with Progress() as pr:
            t = pr.add_task("[cyan]AI Scanning...", total=100)
            self.ai_patterns = self.ai.analyze(self.scanner, max_regions=100)
            pr.update(t, completed=100)
        self.export.save("ai_scan.json", self.ai_patterns)
        console.print(f"[green][+] {len(self.ai_patterns)} regions analyzed[/green]")

    def cmd_sig(self):
        pat = Prompt.ask("[cyan]AOB pattern[/cyan]")
        hits = self.sig.scan(self.scanner, pat)
        console.print(f"[green][+] {len(hits)} hits[/green]")
        self.export.save(f"sig_{int(time.time())}.json", hits)

    def cmd_symbols(self):
        self.symbols = self.sym.from_process(self.pid)
        self.export.save("symbols.json", self.symbols)
        console.print(f"[green][+] {len(self.symbols)} symbols saved[/green]")

    def cmd_disasm(self):
        addr = Prompt.ask("[cyan]Address (hex)[/cyan]")
        try:
            a = int(addr, 16)
            data = self.scanner.read(a, 256)
            for line in self.dis.disasm(data, a, 30):
                console.print(f"[dim]{line}[/dim]")
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    def cmd_export(self):
        meta = {
            "game": self.proc_name,
            "pid": self.pid,
            "exe": self.proc_exe,
            "regions": len(self.scanner.maps) if self.scanner else 0,
            "ai_patterns": self.ai_patterns,
            "symbols": self.symbols,
            "hooks": self.hook_events,
            "clicks": self.click_log,
        }
        self.export.finalize(meta)
        self.export.save_clicks(self.click_log)
        self.export.save_hooks(self.hook_events)

    # ============ FRIDA BASIC ============
    def _ensure_frida(self):
        if not self.frida.session:
            try:
                self.frida.attach(self.pid)
                console.print("[green][+] Frida attached[/green]")
                return True
            except Exception as e:
                console.print(f"[red]Frida failed: {e}[/red]")
                return False
        return True

    def cmd_frida_hook(self):
        if not self._ensure_frida():
            return
        module = Prompt.ask("[cyan]Module[/cyan]", default=self.proc_name or "")
        try:
            self.frida.load_hook("source_extractor.js",
                                 {"MODULE": module, "ADDRESS": ""})
            console.print("[green][+] Hook active[/green]")
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    def cmd_api_trace(self):
        if not self._ensure_frida(): return
        try:
            self.frida.load_hook("api_tracer.js")
            console.print("[green][+] API tracer active[/green]")
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    def cmd_click_log(self):
        if not self._ensure_frida(): return
        try:
            self.frida.load_hook("click_logger.js")
            console.print("[green][+] Click logger active[/green]")
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    def cmd_crypto_hook(self):
        if not self._ensure_frida(): return
        try:
            self.frida.load_hook("crypto_hook.js")
            console.print("[green][+] Crypto active[/green]")
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    def cmd_network_hook(self):
        if not self._ensure_frida(): return
        try:
            self.frida.load_hook("network_hook.js")
            console.print("[green][+] Network active[/green]")
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    def cmd_anti_debug_bypass(self):
        if not self._ensure_frida(): return
        try:
            self.frida.load_hook("anti_debug_bypass.js")
            console.print("[green][+] Anti-debug active[/green]")
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    # ============ CLASSIC UI ============
    def run(self):
        os.system("cls" if sys.platform == "win32" else "clear")
        console.print("[bold cyan]GameReaper DXG - Classic Mode[/bold cyan]")
        console.print("Use the IDA UI for the full experience.\n")
        if Prompt.ask("[cyan]Pick process now?[/cyan]", choices=["y", "n"], default="y") == "y":
            if self.pick():
                self.attach()


# ============================================================
# LOAD ALL EXTENSIONS
# ============================================================
def load_extensions():
    extensions = [
        ("v4", "core.v4_extensions", "extend_dxg_v4"),
        ("v5", "core.v5_extensions", "extend_dxg_v5"),
        ("v6", "core.v6_extensions", "extend_dxg_v6"),
        ("v7", "core.v7_extensions", "extend_dxg_v7"),
        ("v8", "core.v8_extensions", "extend_dxg_v8"),
        ("v9", "core.v9_extensions", "extend_dxg_v9"),
    ]
    for name, module, func in extensions:
        try:
            mod = __import__(module, fromlist=[func])
            getattr(mod, func)(DXG, console, Prompt, DXG_ROOT)
            console.print(f"[green][+] {name} loaded[/green]")
        except ImportError as e:
            console.print(f"[yellow][!] {name} unavailable: {e}[/yellow]")
        except Exception as e:
            console.print(f"[yellow][!] {name} error: {e}[/yellow]")


# ============================================================
# MAIN
# ============================================================
if __name__ == "__main__":
    console.print("[bold cyan]Loading DXG v10.0...[/bold cyan]\n")
    load_extensions()
    console.print()

    # Launch IDA UI
    try:
        from ui.ida_ui import IDAUI
        dxg = DXG()
        ui = IDAUI(dxg)
        ui.run()
    except ImportError as e:
        console.print(f"[red]UI Error: {e}[/red]")
        console.print("[yellow]Falling back to classic mode...[/yellow]")
        DXG().run()
    except Exception as e:
        console.print(f"[red]Fatal: {e}[/red]")
        import traceback
        console.print(traceback.format_exc())
        input("Press Enter...")

# ============================================================
# V11 Extensions
# ============================================================
try:
    from core.v11_extensions import extend_dxg_v11
    extend_dxg_v11(DXG, console, Prompt, DXG_ROOT)
    console.print("[green][+] v11 loaded (PDB, RTTI Namer, Deep Search, Vuln, Suspicious, Injection, Extensions)[/green]")
except ImportError as e:
    console.print(f"[yellow][!] v11 not available: {e}[/yellow]")

# ============================================================
# V15 Extensions - Advanced Features
# ============================================================
try:
    from core.v15_extensions import extend_dxg_v15
    extend_dxg_v15(DXG, console, Prompt, DXG_ROOT)
    console.print("[green][+] v15 loaded (Debugger, Type Recovery, Stealth, Kernel, Diff, Remote, IDE, Docs)[/green]")
except ImportError as e:
    console.print(f"[yellow][!] v15 not available: {e}[/yellow]")

# ============================================================
# V16 Extensions - Ghidra Methods
# ============================================================
try:
    from core.v16_extensions import extend_dxg_v16
    extend_dxg_v16(DXG, console, Prompt, DXG_ROOT)
    console.print("[green][+] v16 loaded (FID, BSim, P-Code, Demangler, ConstProp, TypeInfer, Slicer, SigDB)[/green]")
except ImportError as e:
    console.print(f"[yellow][!] v16 not available: {e}[/yellow]")

# ============================================================
# V19 Extensions - Deep Understanding
# ============================================================
try:
    from core.v19_extensions import extend_dxg_v19
    extend_dxg_v19(DXG, console, Prompt, DXG_ROOT)
    console.print("[green][+] v19 loaded (Behavior, API Correlator, Meaning Extractor, Live Semantic, Trace Analyzer, Source Mapper)[/green]")
except ImportError as e:
    console.print(f"[yellow][!] v19 not available: {e}[/yellow]")

# ============================================================
# V20 Extensions - Ultimate Source Engine
# ============================================================
try:
    from core.v20_extensions import extend_dxg_v20
    extend_dxg_v20(DXG, console, Prompt, DXG_ROOT)
    console.print("[green][+] v20 loaded (Source Engine: CFG, SSA, DFG, AST, Loops, Types, Structs, Optimizer, C Generator)[/green]")
except ImportError as e:
    console.print(f"[yellow][!] v20 not available: {e}[/yellow]")
