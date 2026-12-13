"""
GameReaper DXG v10 - IDA Pro-Style Interface
المميزة: Command Bar + Split Views + Live Navigation
"""
import os
import sys
import time
from pathlib import Path

from rich.console import Console, Group
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich.prompt import Prompt
from rich.columns import Columns
from rich.align import Align

from .theme import style, SPLASH, set_theme, list_themes, get_theme
from .panels import make_header, make_regions_table
from .tree_view import TreeView
from .disasm_view import DisasmView
from .search import SearchEngine
from .command_bar import CommandBar
from .navigator import Navigator
from .status_bar import StatusBar
from .context_menu import ContextMenu
from .layout_engine import LayoutEngine


console = Console()


class IDAUI:
    """The main IDA-style interface"""

    def __init__(self, dxg_instance):
        self.dxg = dxg_instance
        self.nav = Navigator()
        self.status = StatusBar()
        self.disasm = DisasmView()
        self.search = SearchEngine()
        self.layout = LayoutEngine()
        self.cmd_bar = CommandBar(dxg_instance, self)
        self.output_log = []
        self.auto_save_time = time.time()

    # ============================================================
    # SPLASH
    # ============================================================
    def show_splash(self):
        os.system("cls" if sys.platform == "win32" else "clear")
        console.print(SPLASH)
        for i in range(4):
            console.print(f"[{style('fg_dim')}]  initializing module{i+1}/4...[/]")
            time.sleep(0.15)

    # ============================================================
    # SETUP
    # ============================================================
    def setup_screen(self):
        os.system("cls" if sys.platform == "win32" else "clear")
        console.print(make_header("SETUP", "Choose your starting point"))
        console.print()

        t = Table(box=None, show_header=False)
        t.add_column("k", style=style("primary"), width=5)
        t.add_column("d", style=style("fg"))
        t.add_row("1", "🎯 Pick running process")
        t.add_row("2", "🚀 Launch game from exe")
        t.add_row("3", "🔗 Attach by PID")
        t.add_row("4", "📂 Prepare game (no launch)")
        t.add_row("5", "📚 Open saved game")
        t.add_row("6", "🎨 Change theme")
        t.add_row("0", "❌ Exit")
        console.print(t)
        console.print()

        opt = Prompt.ask(f"[{style('primary')}]>>[/]", default="1")

        if opt == "1":
            if self.dxg.pick():
                self.dxg.attach()
                self.status.set_message("Attached")
        elif opt == "2":
            self.dxg.cmd_launch_simple()
        elif opt == "3":
            pid = Prompt.ask("[cyan]PID[/cyan]")
            try:
                self.dxg.pid = int(pid)
                self.dxg.attach()
                self.status.set_message(f"Attached to {pid}")
            except ValueError:
                pass
        elif opt == "4":
            self.dxg.cmd_prepare_game()
        elif opt == "5":
            self.dxg.cmd_list_games()
        elif opt == "6":
            self.theme_menu()
            return self.setup_screen()
        elif opt == "0":
            raise SystemExit

    def theme_menu(self):
        console.print(f"\n[cyan]Available themes:[/cyan] {', '.join(list_themes())}")
        name = Prompt.ask(f"[{style('primary')}]Theme[/]", default="ida_dark")
        result = set_theme(name)
        console.print(f"[green]✓ Theme: {result}[/green]")
        time.sleep(0.5)

    # ============================================================
    # MAIN MENU (with Command Bar)
    # ============================================================
    def main_menu(self):
        while True:
            os.system("cls" if sys.platform == "win32" else "clear")
            self._render_header()
            self._render_main_menu()
            self._render_status()

            # Check auto-save
            if time.time() - self.auto_save_time > 60:
                self._auto_save()
                self.auto_save_time = time.time()

            console.print()
            line = Prompt.ask(f"[{style('primary')} bold]DXG>[/]", default="")

            if not line:
                continue

            # Check if it's a command (starts with :)
            if line.startswith(":"):
                cmd = line[1:]
                result = self.cmd_bar.execute(cmd)
                if result:
                    self.log(result)
                    console.print(result)
                    Prompt.ask(f"[{style('fg_dim')}]Enter[/]", default="")
            elif line.isdigit():
                self.handle_choice(line)
            else:
                # Try as command
                result = self.cmd_bar.execute(line)
                if result:
                    self.log(result)
                    console.print(result)
                    Prompt.ask(f"[{style('fg_dim')}]Enter[/]", default="")

    # ============================================================
    # RENDER HELPERS
    # ============================================================
    def _render_header(self):
        uptime = time.time() - getattr(self.dxg, "_start_time", time.time())
        target = getattr(self.dxg, "proc_name", "no target")
        pid = getattr(self.dxg, "pid", "-")
        console.print(Panel.fit(
            f"[bold {style('primary')}]⚡ GameReaper DXG v10.0[/bold {style('primary')}]"
            f"  [dim]· Target: {target}[/dim]"
            f"  [dim]· PID: {pid}[/dim]"
            f"  [dim]· Uptime: {uptime:.0f}s[/dim]",
            border_style=style("border_focus")
        ))

    def _render_main_menu(self):
        # Load current state
        has_target = bool(getattr(self.dxg, "pid", None))
        has_scanner = bool(getattr(self.dxg, "scanner", None))

        status_marker = "[green]●[/green]" if has_target else "[red]○[/red]"
        console.print(f"{status_marker} Status: "
                      f"[cyan]{'Active' if has_target else 'No target'}[/cyan]\n")

        groups = [
            ("🎯 TARGET", [
                ("1", "Pick Process"),
                ("2", "Launch Game"),
                ("3", "Attach by PID"),
                ("4", "Prepare Game"),
                ("5", "Saved Games"),
            ]),
            ("🔍 ANALYSIS", [
                ("10", "AI Memory Scan"),
                ("11", "Signature Scan"),
                ("12", "Hunt Main"),
                ("13", "RTTI / Vtables"),
                ("14", "FLIRT Sig"),
                ("15", "Obfuscation"),
            ]),
            ("🪝 FRIDA", [
                ("20", "Hook Everything"),
                ("21", "API Tracer"),
                ("22", "Click Logger"),
                ("23", "Crypto Hook"),
                ("24", "Network Hook"),
                ("25", "Anti-Debug Bypass"),
            ]),
            ("🧠 DECOMPILE", [
                ("30", "Ghidra (F5)"),
                ("31", "RetDec"),
                ("32", "Fusion"),
                ("33", "Clean Source"),
                ("34", "Call Tree"),
            ]),
            ("🛠️  RE TOOLS", [
                ("40", "Hex Viewer"),
                ("41", "Graph View"),
                ("42", "Pointer Scanner"),
                ("43", "Value Scanner"),
                ("44", "Breakpoints"),
                ("45", "HLIL/MLIL/LLIL"),
                ("46", "P-Code"),
                ("47", "Emulator"),
                ("48", "Symbolic Exec"),
                ("49", "YARA"),
                ("50", "API Monitor"),
                ("51", "Script Engine"),
                ("52", "Patch Editor"),
            ]),
            ("🌲 VIEWS", [
                ("60", "Tree View"),
                ("61", "Regions"),
                ("62", "Source"),
                ("63", "Search"),
                ("64", "Dashboard"),
                ("65", "Hotkeys"),
            ]),
            ("⚛️  QUANTUM", [
                ("80", "Quantum Dashboard"),
                ("81", "Live Mode"),
                ("82", "Heatmap"),
                ("83", "AI Suggestions"),
                ("84", "Save State"),
            ]),
            ("🔬 ADVANCED (v11)", [
                ("90", "📄 PDB Symbols"),
                ("91", "🏷️  RTTI Auto-Namer"),
                ("92", "🔍 Deep Search"),
                ("93", "🛡️  Vulnerability Scan"),
                ("94", "🕵️  Suspicious Code"),
                ("95", "💉 Code Injection"),
                ("96", "🧩 Extensions"),
            ]),
            ("⚔️  ADVANCED (v15)", [
                ("A0", "🐛 Debugger (x64dbg)"),
                ("A1", "🧬 Type Recovery (IDA)"),
                ("A2", "🛡️ Stealth Mode"),
                ("A3", "🔓 Kernel Reader"),
                ("A4", "🔀 Binary Diff"),
                ("A5", "🌐 Remote Debug"),
                ("A6", "📝 Script IDE"),
                ("A7", "📖 Auto Docs"),
                ("A8", "💉 Shellcode Gen"),
                ("A9", "💣 Exploit Builder"),
                ("AA", "🏪 Extension Store"),
            ]),
            ("🔬 GHIDRA METHODS (v16)", [
                ("B0", "🎯 Function ID (FID)"),
                ("B1", "🔬 BSim Fuzzy Match"),
                ("B2", "⚙️  P-Code IR"),
                ("B3", "📛 Demangler"),
                ("B4", "🔢 Const Propagation"),
                ("B5", "🧬 Type Inference"),
                ("B6", "📊 Program Slicer"),
                ("B7", "💾 Signature DB"),
            ]),
            ("🧠 DEEP UNDERSTANDING (v19)", [
                ("C0", "🎯 Full Deep Analysis (كل شي)"),
                ("C1", "🔄 Behavior Tracer"),
                ("C2", "🔗 API Correlator"),
                ("C3", "🎨 Meaning Extractor"),
                ("C4", "⚡ Live Semantic"),
                ("C5", "📊 Trace Analyzer"),
                ("C6", "🗺️  Source Mapper"),
            ]),
            ("⚙️  SOURCE ENGINE (v20)", [
                ("D0", "🎯 Extract Real Names (RTTI+Strings)"),
                ("D1", "🔬 Recover Function (C source)"),
                ("D2", "📦 Batch Recovery (multi)"),
                ("D3", "🔍 Advanced Analysis"),
                ("D4", "📁 Export Full Project"),
            ]),
            ("💾 SYSTEM", [
                ("70", "Export"),
                ("71", "Open Output"),
                ("72", "Classic UI"),
                ("73", "Change Theme"),
                ("74", "Auto-Export Toggle"),
                ("0",  "Exit"),
            ]),
        ]

        tables = []
        for group_name, items in groups:
            t = Table(box=None, show_header=False, padding=(0, 1), expand=False)
            t.add_column("key", style=style("accent"), width=4)
            t.add_column("desc", style=style("fg"))
            t.add_row(f"[{style('title')}]{group_name}[/]", "")
            for key, desc in items:
                t.add_row(f"[{style('primary')}]{key}[/]", desc)
            tables.append(t)

        console.print(Columns(tables, equal=True, expand=True))

    def _render_status(self):
        parts = []
        if getattr(self.dxg, "hook_events", None):
            parts.append(f"[{style('symbol')}]Hooks: {len(self.dxg.hook_events)}[/]")
        if getattr(self.dxg, "symbols", None):
            parts.append(f"[{style('primary')}]Sym: {len(self.dxg.symbols)}[/]")
        if getattr(self.dxg, "scanner", None):
            try:
                parts.append(f"[{style('info')}]Regions: {len(self.dxg.scanner.list_regions())}[/]")
            except Exception:
                pass

        parts.append(f"[{style('accent')}]Type :help or a number[/]")
        console.print(" │ ".join(parts))

    def log(self, msg):
        self.output_log.append(msg)
        if len(self.output_log) > 100:
            self.output_log = self.output_log[-50:]

    # ============================================================
    # CHOICE HANDLER
    # ============================================================
    def handle_choice(self, c):
        c = str(c).strip().upper()
        try:
            # TARGET
            if c == "1":
                if self.dxg.pick():
                    self.dxg.attach()
            elif c == "2": self.dxg.cmd_launch_simple()
            elif c == "3": pass
            elif c == "4": self.dxg.cmd_prepare_game()
            elif c == "5": self.dxg.cmd_list_games()
            elif c == "6": self.theme_menu()

            # ANALYSIS
            elif c == "10": self.dxg.cmd_scan()
            elif c == "11": self.dxg.cmd_sig()
            elif c == "12": self.dxg.cmd_hunt_main()
            elif c == "13": self.dxg.cmd_rtti()
            elif c == "14": self.dxg.cmd_flirt()
            elif c == "15": self.dxg.cmd_obfuscation()

            # FRIDA
            elif c == "20": self.dxg.cmd_launch_and_analyze()
            elif c == "21": self.dxg.cmd_api_trace()
            elif c == "22": self.dxg.cmd_click_log()
            elif c == "23": self.dxg.cmd_crypto_hook()
            elif c == "24": self.dxg.cmd_network_hook()
            elif c == "25": self.dxg.cmd_anti_debug_bypass()

            # DECOMPILE
            elif c == "30": self.dxg.cmd_decompile_with_ghidra()
            elif c == "31": self.dxg.cmd_decompile_retdec()
            elif c == "32": self.dxg.cmd_decompile_fusion()
            elif c == "33": self.dxg.cmd_clean_code()
            elif c == "34": self.dxg.cmd_show_call_tree()

            # RE TOOLS
            elif c == "40": self.dxg.cmd_hex_view()
            elif c == "41": self.dxg.cmd_graph_view()
            elif c == "42": self.dxg.cmd_pointer_scan()
            elif c == "43": self.dxg.cmd_value_scan()
            elif c == "44": self.dxg.cmd_breakpoints()
            elif c == "45": self.dxg.cmd_hlil_view()
            elif c == "46": self.dxg.cmd_pcode_view()
            elif c == "47": self.dxg.cmd_emulator()
            elif c == "48": self.dxg.cmd_symbolic()
            elif c == "49": self.dxg.cmd_yara()
            elif c == "50": self.dxg.cmd_api_monitor()
            elif c == "51": self.dxg.cmd_scripting()
            elif c == "52": self.dxg.cmd_patch_editor()

            # VIEWS
            elif c == "60": self.tree_view()
            elif c == "61": self.regions_view()
            elif c == "62": self.source_view()
            elif c == "63": self.search_view()
            elif c == "64": self.dxg.cmd_dashboard()
            elif c == "65": self.dxg.cmd_hotkeys()

            # QUANTUM
            elif c == "80": self.dxg.cmd_quantum()
            elif c == "81": self.dxg.cmd_quantum_live()
            elif c == "82": self.dxg.cmd_heatmap()
            elif c == "83": self.dxg.cmd_ai_suggestions()
            elif c == "84": self.dxg.cmd_quantum_save()

            # V11 Advanced
            elif c == "90": self.dxg.cmd_pdb()
            elif c == "91": self.dxg.cmd_rtti_namer()
            elif c == "92": self.dxg.cmd_deep_search()
            elif c == "93": self.dxg.cmd_vuln_scan()
            elif c == "94": self.dxg.cmd_suspicious_scan()
            elif c == "95": self.dxg.cmd_injection()
            elif c == "96": self.dxg.cmd_extensions()

            # V15 Advanced
            elif c.upper() == "A0": self.dxg.cmd_debugger(); self.pause()
            elif c.upper() == "A1": self.dxg.cmd_type_recovery(); self.pause()
            elif c.upper() == "A2": self.dxg.cmd_stealth(); self.pause()
            elif c.upper() == "A3": self.dxg.cmd_kernel_read(); self.pause()
            elif c.upper() == "A4": self.dxg.cmd_binary_diff(); self.pause()
            elif c.upper() == "A5": self.dxg.cmd_remote_server(); self.pause()
            elif c.upper() == "A6": self.dxg.cmd_script_ide(); self.pause()
            elif c.upper() == "A7": self.dxg.cmd_auto_docs(); self.pause()
            elif c.upper() == "A8": self.dxg.cmd_shellcode(); self.pause()
            elif c.upper() == "A9": self.dxg.cmd_exploit_builder(); self.pause()

            # V16 Ghidra Methods
            elif c.upper() == "B0": self.dxg.cmd_fid_matcher(); self.pause()
            elif c.upper() == "B1": self.dxg.cmd_bsim(); self.pause()
            elif c.upper() == "B2": self.dxg.cmd_pcode_ghidra(); self.pause()
            elif c.upper() == "B3": self.dxg.cmd_demangler(); self.pause()
            elif c.upper() == "B4": self.dxg.cmd_const_prop(); self.pause()
            elif c.upper() == "B5": self.dxg.cmd_type_infer(); self.pause()
            elif c.upper() == "B6": self.dxg.cmd_slicer(); self.pause()
            elif c.upper() == "B7": self.dxg.cmd_sig_db(); self.pause()

            # V19 Deep Understanding
            elif c.upper() == "C0": self.dxg.cmd_deep_analysis(); self.pause()
            elif c.upper() == "C1": self.dxg.cmd_behavior_trace(); self.pause()
            elif c.upper() == "C2": self.dxg.cmd_api_correlate(); self.pause()
            elif c.upper() == "C3": self.dxg.cmd_extract_meaning(); self.pause()
            elif c.upper() == "C4": self.dxg.cmd_live_semantic(); self.pause()
            elif c.upper() == "C5": self.dxg.cmd_trace_analysis(); self.pause()
            elif c.upper() == "C6": self.dxg.cmd_source_mapper(); self.pause()
            # V20 Source Engine
            elif c.upper() == "D0": self.dxg.cmd_extract_real_names(); self.pause()
            elif c.upper() == "D1": self.dxg.cmd_recover_function(); self.pause()
            elif c.upper() == "D2": self.dxg.cmd_batch_recovery(); self.pause()
            elif c.upper() == "D3": self.dxg.cmd_advanced_analysis(); self.pause()
            elif c.upper() == "D4": self.dxg.cmd_export_project(); self.pause()

            # SYSTEM
            elif c == "70": self.dxg.cmd_export()
            elif c == "71": self.open_output()
            elif c == "72": self.dxg.run()
            elif c == "73": self.theme_menu()
            elif c == "74":
                self.auto_save_enabled = not getattr(self, "auto_save_enabled", True)
                self.status.set_message(f"Auto-save: {self.auto_save_enabled}")
            elif c == "0":
                try:
                    self.dxg.cmd_export()
                except Exception:
                    pass
                raise SystemExit

            else:
                self.status.set_message(f"Unknown option: {c}")

            if c not in ("0",):
                Prompt.ask(f"[{style('fg_dim')}]Enter[/]", default="")

        except SystemExit:
            raise
        except Exception as e:
            console.print(f"[{style('danger')}]Error: {e}[/]")
            import traceback
            console.print(f"[{style('comment')}]{traceback.format_exc()}[/]")
            Prompt.ask(f"[{style('fg_dim')}]Enter[/]", default="")

    # ============================================================
    # SUB VIEWS
    # ============================================================
    def tree_view(self):
        os.system("cls" if sys.platform == "win32" else "clear")
        console.print(make_header("TREE VIEW"))
        if not self.dxg.scanner:
            console.print("[yellow]No process[/yellow]")
            return
        t = TreeView("DXG Analysis")
        for r in self.dxg.scanner.list_regions()[:30]:
            t.add_region(r["start"], r["size"], r["perms"], r["path"])
        console.print(t.get())

    def regions_view(self):
        os.system("cls" if sys.platform == "win32" else "clear")
        if not self.dxg.scanner:
            console.print("[yellow]No process[/yellow]")
            return
        console.print(make_regions_table(self.dxg.scanner.list_regions(), limit=50))

    def source_view(self):
        from utils.paths import DXG_ROOT
        os.system("cls" if sys.platform == "win32" else "clear")
        console.print(make_header("SOURCE CODE"))
        decompiled = DXG_ROOT / "decompiled"
        if not decompiled.exists():
            console.print("[yellow]No decompiled output[/yellow]")
            return
        files = list(decompiled.rglob("*.c"))[:30]
        if not files:
            console.print("[yellow]No .c files[/yellow]")
            return
        for i, f in enumerate(files):
            console.print(f"  [{style('primary')}]{i}[/] {f.name}")
        idx = Prompt.ask(f"[{style('primary')}]Show #[/]", default="q")
        if idx.isdigit() and int(idx) < len(files):
            content = files[int(idx)].read_text(encoding="utf-8", errors="ignore")
            console.print(Panel(content[:5000], border_style=style("border_focus")))

    def search_view(self):
        os.system("cls" if sys.platform == "win32" else "clear")
        console.print(make_header("SEARCH"))
        q = Prompt.ask(f"[{style('primary')}]Query[/]")
        if not q:
            return
        self.search.index_functions(getattr(self.dxg, "symbols", []))
        results = self.search.search(q)
        if not results:
            console.print("[yellow]No results[/yellow]")
            return
        t = Table(title=f"Results for '{q}'")
        t.add_column("Category", style="cyan")
        t.add_column("Item", style="white")
        t.add_column("Score", style="yellow")
        for r in results[:50]:
            item = r["item"]
            name = item.get("name") if isinstance(item, dict) else str(item)
            t.add_row(r["category"], str(name)[:70], str(r["score"]))
        console.print(t)

    def open_output(self):
        from utils.paths import DXG_ROOT
        console.print(f"[cyan]{DXG_ROOT}[/cyan]")
        try:
            if sys.platform == "win32":
                os.startfile(str(DXG_ROOT))
            else:
                os.system(f"xdg-open '{DXG_ROOT}' &")
        except Exception:
            pass

    def _auto_save(self):
        """Auto-save every 60s"""
        if not getattr(self, "auto_save_enabled", True):
            return
        try:
            from utils.paths import DXG_ROOT
            autosave_dir = DXG_ROOT / "sessions" / "autosave"
            autosave_dir.mkdir(parents=True, exist_ok=True)

            import json
            state = {
                "ts": time.time(),
                "pid": getattr(self.dxg, "pid", None),
                "proc_name": getattr(self.dxg, "proc_name", None),
                "hook_events": len(getattr(self.dxg, "hook_events", [])),
                "symbols": len(getattr(self.dxg, "symbols", [])),
            }
            (autosave_dir / "state.json").write_text(
                json.dumps(state, indent=2), encoding="utf-8"
            )
            self.status.set_message("Auto-saved", duration=1)
        except Exception:
            pass

    # ============================================================
    # RUN
    # ============================================================
    def run(self):
        self.dxg._start_time = time.time()
        self.auto_save_enabled = True
        try:
            self.show_splash()
            self.setup_screen()
            self.main_menu()
        except SystemExit:
            console.print(f"\n[{style('primary')}]Goodbye![/]")
        except KeyboardInterrupt:
            console.print(f"\n[{style('warning')}]Interrupted[/]")
