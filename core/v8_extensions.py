"""
V8 Extensions - All the ultimate features
"""

def extend_dxg_v8(DXG, console, Prompt, DXG_ROOT):
    """Add all v8 features"""

    # ============ HEX VIEWER ============
    def cmd_hex_view(self):
        from core.hex_viewer import HexViewer
        if not self.scanner:
            console.print("[red]No process attached[/red]")
            return
        addr_str = Prompt.ask("[cyan]Start address (hex)[/cyan]", default="0")
        try:
            addr = int(addr_str, 16)
        except ValueError:
            addr = 0
        hv = HexViewer(self.scanner, start_addr=addr)
        hv.interactive()

    # ============ GRAPH VIEW ============
    def cmd_graph_view(self):
        from core.graph_view import GraphView
        from core.call_tree import CallTreeBuilder

        if not self.hook_events:
            console.print("[yellow]No hook events. Run hooks first.[/yellow]")
            return

        builder = CallTreeBuilder()
        builder.build_from_hook_events(self.hook_events)

        gv = GraphView()
        for (caller, callee), count in builder.flat_calls.items():
            gv.add_node(caller, caller, "function")
            gv.add_node(callee, callee, "function")
            gv.add_edge(caller, callee, str(count))

        out_dir = DXG_ROOT / "reports"
        gv.export_dot(out_dir / "call_graph.dot")
        gv.export_mermaid(out_dir / "call_graph.md")
        gv.export_json(out_dir / "call_graph.json")
        console.print(f"[green]✓ Exported to {out_dir}[/green]")

    # ============ POINTER SCANNER ============
    def cmd_pointer_scan(self):
        from core.pointer_scanner import PointerScanner

        if not self.scanner:
            console.print("[red]No process[/red]")
            return

        ps = PointerScanner(self.scanner)
        console.print("[cyan]Building pointer map (may take 30s)...[/cyan]")
        total = ps.build_pointer_map(max_regions=30)
        console.print(f"[green]✓ {total:,} pointers found[/green]")

        target = Prompt.ask("[cyan]Target address (hex)[/cyan]")
        try:
            addr = int(target, 16)
        except ValueError:
            console.print("[red]Invalid address[/red]")
            return

        console.print("[cyan]Finding chains...[/cyan]")
        chains = ps.find_chains(addr, max_depth=4, max_results=30)

        if not chains:
            console.print("[yellow]No chains found[/yellow]")
            return

        from rich.table import Table
        t = Table(title=f"Pointer chains to 0x{addr:x}")
        t.add_column("#", style="cyan")
        t.add_column("Chain", style="green")
        for i, chain in enumerate(chains[:20]):
            path = " → ".join(f"0x{p[0]:x}" for p in chain)
            t.add_row(str(i), path)
        console.print(t)

    # ============ VALUE SCANNER ============
    def cmd_value_scan(self):
        from core.value_scanner import ValueScanner

        if not self.scanner:
            console.print("[red]No process[/red]")
            return

        vs = ValueScanner(self.scanner)
        value_str = Prompt.ask("[cyan]Value[/cyan]")
        vtype = Prompt.ask("[cyan]Type (int32/int64/float/double/string)[/cyan]", default="int32")

        try:
            if vtype == "float":
                value = float(value_str)
            elif vtype == "double":
                value = float(value_str)
            elif vtype in ("string", "bytes"):
                value = value_str
            else:
                value = int(value_str)
        except ValueError:
            console.print("[red]Invalid value[/red]")
            return

        console.print("[cyan]Scanning...[/cyan]")
        results = vs.scan(value, vtype, max_regions=30)
        console.print(f"[green]✓ {len(results)} results[/green]")

        from rich.table import Table
        t = Table()
        t.add_column("#", style="cyan")
        t.add_column("Address", style="green")
        t.add_column("Region", style="dim")
        for i, r in enumerate(results[:30]):
            t.add_row(str(i), hex(r["addr"]), r.get("region", "?")[:40])
        console.print(t)

        # Next scan?
        if Prompt.ask("[cyan]Filter (next scan)?[/cyan]", choices=["y", "n"], default="n") == "y":
            new_val = Prompt.ask("[cyan]New value[/cyan]")
            try:
                nv = float(new_val) if vtype in ("float", "double") else int(new_val)
                filtered = vs.filter(nv, vtype)
                console.print(f"[green]✓ {len(filtered)} remaining[/green]")
            except ValueError:
                pass

    # ============ BREAKPOINTS ============
    def cmd_breakpoints(self):
        from core.breakpoints import BreakpointManager

        bpm = BreakpointManager(frida_engine=self.frida)
        console.print("[cyan]Breakpoint Manager[/cyan]")
        console.print("  1 - Set software BP")
        console.print("  2 - Set memory write BP")
        console.print("  3 - List BPs")
        console.print("  4 - Load to Frida")
        opt = Prompt.ask("[green]>>[/green]", default="1")

        if opt == "1":
            addr = Prompt.ask("[cyan]Address (hex)[/cyan]")
            try:
                bp = bpm.set_software_bp(int(addr, 16))
                console.print(f"[green]✓ BP @ {hex(bp.addr)}[/green]")
            except ValueError:
                console.print("[red]Invalid[/red]")
        elif opt == "2":
            addr = Prompt.ask("[cyan]Address[/cyan]")
            try:
                bp = bpm.set_memory_write_bp(int(addr, 16))
                console.print(f"[green]✓ HW BP @ {hex(bp.addr)}[/green]")
            except ValueError:
                pass
        elif opt == "3":
            for bp in bpm.all_bps():
                console.print(f"  0x{bp.addr:x} ({bp.kind.value})")
        elif opt == "4":
            result = bpm.load_to_frida()
            console.print(f"[green]{result}[/green]")

    # ============ HLIL VIEW ============
    def cmd_hlil_view(self):
        from core.hlil_view import HLILView
        if not self.scanner:
            console.print("[red]No process[/red]")
            return
        addr_str = Prompt.ask("[cyan]Address (hex)[/cyan]")
        try:
            addr = int(addr_str, 16)
        except ValueError:
            return
        data = self.scanner.read(addr, 256)
        asm = self.dis.disasm(data, addr, 40)
        view = HLILView(self.dis)
        view.display_all_levels(asm)

    # ============ EMULATOR ============
    def cmd_emulator(self):
        from core.emulator import Emulator
        emu = Emulator()
        if not emu.available():
            console.print("[red]unicorn not installed[/red]")
            return

        addr_str = Prompt.ask("[cyan]Code address (hex)[/cyan]")
        try:
            addr = int(addr_str, 16)
        except ValueError:
            return
        size = int(Prompt.ask("[cyan]Code size[/cyan]", default="128"))
        code = self.scanner.read(addr, size)

        emu.setup(code_addr=0x400000)
        emu.write_code(0x400000, code)
        console.print("[cyan]Emulating...[/cyan]")
        result = emu.emulate(0x400000, 0x400000 + size, count=1000)
        console.print(f"[green]{result}[/green]")

        out = DXG_ROOT / "reports" / "emu_trace.json"
        emu.export_trace(out)
        console.print(f"[green]✓ Trace saved: {out}[/green]")

    # ============ SYMBOLIC EXEC ============
    def cmd_symbolic(self):
        from core.symbolic_exec import SymbolicExec
        sx = SymbolicExec()
        if not sx.available():
            console.print("[yellow]angr not installed[/yellow]")
            return
        if not self.proc_exe:
            console.print("[red]No exe path[/red]")
            return
        console.print(f"[cyan]Loading {self.proc_exe}...[/cyan]")
        r = sx.load_binary(self.proc_exe)
        console.print(f"[green]{r}[/green]")

    # ============ YARA ============
    def cmd_yara(self):
        from core.yara_scanner import YaraScanner
        ys = YaraScanner()
        if not ys.available():
            console.print("[red]yara-python not installed[/red]")
            return

        console.print("[cyan]YARA Options[/cyan]")
        console.print("  1 - Load rules from folder")
        console.print("  2 - Create custom rule")
        console.print("  3 - Scan process memory")
        opt = Prompt.ask("[green]>>[/green]", default="1")

        if opt == "1":
            r = ys.load_all_rules()
            console.print(f"[green]{r}[/green]")
        elif opt == "2":
            name = Prompt.ask("Rule name")
            pattern = Prompt.ask("Hex pattern (e.g., 48 8B 05)")
            r = ys.create_custom_rule(name, pattern)
            console.print(f"[green]{r}[/green]")
        elif opt == "3":
            if not ys.compiled:
                console.print("[red]No rules loaded[/red]")
                return
            console.print("[cyan]Scanning...[/cyan]")
            matches = ys.scan_memory(self.scanner)
            console.print(f"[green]✓ {len(matches)} matches[/green]")

    # ============ API MONITOR ============
    def cmd_api_monitor(self):
        from core.api_monitor import APIMonitor

        # Build from hook events
        monitor = APIMonitor()
        for evt in self.hook_events:
            if evt.get("type") == "api":
                monitor.log_call(
                    evt.get("dll", "?"),
                    evt.get("fn", "?"),
                    evt.get("args", []),
                    evt.get("ret"),
                )

        if not monitor.calls:
            console.print("[yellow]No API events captured. Run API tracer first.[/yellow]")
            return

        report = monitor.report()
        console.print(f"[cyan]Total: {report['total_calls']}[/cyan]")
        console.print(f"[cyan]Unique: {report['unique_apis']}[/cyan]")
        console.print()

        from rich.table import Table
        t = Table(title="Top APIs")
        t.add_column("#", style="cyan")
        t.add_column("API", style="green")
        t.add_column("Count", style="yellow", justify="right")
        for i, (api, count) in enumerate(report["top_apis"]):
            t.add_row(str(i+1), api, str(count))
        console.print(t)

        # Categories
        console.print()
        ct = Table(title="By Category")
        ct.add_column("Category", style="magenta")
        ct.add_column("Calls", style="yellow", justify="right")
        for cat, count in sorted(report["categories"].items(), key=lambda x: -x[1]):
            ct.add_row(cat, str(count))
        console.print(ct)

    # ============ SCRIPTING ============
    def cmd_scripting(self):
        from core.scripting import ScriptEngine

        engine = ScriptEngine(self)

        console.print("[cyan]Script Engine[/cyan]")
        console.print("  1 - Run inline code")
        console.print("  2 - Run file")
        console.print("  3 - Show examples")
        opt = Prompt.ask("[green]>>[/green]", default="1")

        if opt == "1":
            console.print("[dim]Enter code (empty line to finish):[/dim]")
            lines = []
            while True:
                line = Prompt.ask("", default="")
                if not line:
                    break
                lines.append(line)
            code = "\n".join(lines)
            result = engine.run(code)
            console.print(f"[green]{result.get('output', '')}[/green]")
            if result.get("traceback"):
                console.print(f"[red]{result['traceback']}[/red]")
        elif opt == "2":
            path = Prompt.ask("[cyan]File path[/cyan]")
            result = engine.run_file(path)
            console.print(f"[green]{result.get('output', '')}[/green]")
        elif opt == "3":
            examples = engine.example_scripts()
            for name, code in examples.items():
                console.print(f"\n[bold cyan]── {name} ──[/bold cyan]")
                console.print(f"[dim]{code}[/dim]")

    # ============ P-CODE ============
    def cmd_pcode_view(self):
        from core.pcode_view import PCodeView
        if not self.scanner:
            console.print("[red]No process[/red]")
            return
        addr_str = Prompt.ask("[cyan]Address (hex)[/cyan]")
        try:
            addr = int(addr_str, 16)
        except ValueError:
            return
        data = self.scanner.read(addr, 256)
        asm = self.dis.disasm(data, addr, 40)
        pc = PCodeView()
        lines = pc.from_asm(asm)
        for line in lines:
            console.print(f"[dim]{line}[/dim]")

    # ============ PATCH EDITOR ============
    def cmd_patch_editor(self):
        from core.patch_editor import PatchEditor
        if not self.scanner:
            console.print("[red]No process[/red]")
            return
        pe = PatchEditor(self.scanner)
        console.print("  1 - Patch bytes")
        console.print("  2 - NOP out")
        console.print("  3 - Save history")
        opt = Prompt.ask("[green]>>[/green]", default="1")
        if opt == "1":
            addr_str = Prompt.ask("[cyan]Address (hex)[/cyan]")
            hex_bytes = Prompt.ask("[cyan]Bytes (hex, e.g., 90 90 90)[/cyan]")
            try:
                addr = int(addr_str, 16)
                data = bytes(int(b, 16) for b in hex_bytes.split())
                result = pe.patch_bytes(addr, data)
                console.print(f"[green]✓ {result}[/green]")
            except Exception as e:
                console.print(f"[red]{e}[/red]")
        elif opt == "2":
            addr_str = Prompt.ask("[cyan]Address[/cyan]")
            size = int(Prompt.ask("Size", default="4"))
            try:
                addr = int(addr_str, 16)
                result = pe.patch_nops(addr, size)
                console.print(f"[green]✓ {result}[/green]")
            except Exception as e:
                console.print(f"[red]{e}[/red]")
        elif opt == "3":
            p = pe.save_history()
            console.print(f"[green]✓ Saved: {p}[/green]")

    # ============ HOTKEYS ============
    def cmd_hotkeys(self):
        from core.hotkeys import HotkeyManager
        hm = HotkeyManager()
        hm.show_help()

    # Attach
    DXG.cmd_hex_view = cmd_hex_view
    DXG.cmd_graph_view = cmd_graph_view
    DXG.cmd_pointer_scan = cmd_pointer_scan
    DXG.cmd_value_scan = cmd_value_scan
    DXG.cmd_breakpoints = cmd_breakpoints
    DXG.cmd_hlil_view = cmd_hlil_view
    DXG.cmd_emulator = cmd_emulator
    DXG.cmd_symbolic = cmd_symbolic
    DXG.cmd_yara = cmd_yara
    DXG.cmd_api_monitor = cmd_api_monitor
    DXG.cmd_scripting = cmd_scripting
    DXG.cmd_pcode_view = cmd_pcode_view
    DXG.cmd_patch_editor = cmd_patch_editor
    DXG.cmd_hotkeys = cmd_hotkeys

    return DXG
