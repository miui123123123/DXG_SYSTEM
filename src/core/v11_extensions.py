"""
V11 Extensions - PDB, RTTI Namer, Deep Search, Vulnerabilities, Suspicious, Injection, Extensions
"""

def extend_dxg_v11(DXG, console, Prompt, DXG_ROOT):
    """Add v11 features"""

    # ============ PDB ============
    def cmd_pdb(self):
        from core.pdb_parser import PDBParser
        from core.game_manager import GameManager

        pdb_path = Prompt.ask("[cyan]PDB path (or auto)[/cyan]", default="auto").strip()

        if pdb_path.lower() == "auto":
            if not self.proc_exe:
                console.print("[red]No exe path[/red]")
                return
            parser = PDBParser(self.proc_exe)
            candidate = parser.find_matching_pdb(self.proc_exe)
            if not candidate:
                console.print("[yellow]No PDB found next to exe[/yellow]")
                console.print("[dim]Place .pdb next to .exe[/dim]")
                return
            pdb_path = str(candidate)

        console.print(f"[cyan]Loading: {pdb_path}[/cyan]")
        parser = PDBParser(pdb_path)
        try:
            parser.load()
            result = parser.parse()
            console.print(f"[green]✓ {result}[/green]")
            out = parser.export_json()
            console.print(f"[green]Saved: {out}[/green]")
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    # ============ RTTI NAMER ============
    def cmd_rtti_namer(self):
        from core.rtti_namer import RTTINamer
        from core.rtti_decoder import RTTIDecoder
        from core.game_manager import GameManager

        if not self.scanner:
            console.print("[red]No process[/red]")
            return

        console.print("[cyan][1/2] Extracting RTTI...[/cyan]")
        is_pe = self.proc_exe and self.proc_exe.lower().endswith(".exe")
        decoder = RTTIDecoder(self.scanner, is_pe=is_pe)
        classes = decoder.scan_msvc_rtti() if is_pe else decoder.scan_itanium_rtti()
        vtables = decoder.scan_vtables()

        console.print(f"[green]Found {len(classes)} classes, {len(vtables)} vtables[/green]")

        console.print("[cyan][2/2] Generating names...[/cyan]")
        namer = RTTINamer()
        r1 = namer.auto_name_vtables(vtables)
        r2 = namer.name_from_rtti_classes(classes)

        console.print(f"[green]✓ {len(r1)} vtable method names[/green]")
        console.print(f"[green]✓ {len(r2)} class-related names[/green]")

        out = namer.export_renames()
        console.print(f"[green]Saved: {out}[/green]")

        # Show samples
        from rich.table import Table
        t = Table(title="Sample Renames")
        t.add_column("Address", style="green")
        t.add_column("New Name", style="cyan")
        t.add_column("Source", style="dim")
        for r in list(namer.renames.values())[:20]:
            t.add_row(str(r["addr"]), r["new_name"][:50], r["source"])
        console.print(t)

    # ============ DEEP SEARCH ============
    def cmd_deep_search(self):
        from core.deep_search import DeepSearch

        console.print("[bold cyan]═══ DEEP SEARCH ═══[/bold cyan]")
        console.print("[dim]Search memory, symbols, RTTI, decompiled code...[/dim]")
        console.print("[dim]Examples:[/dim]")
        console.print("[dim]  · 48 8B 05 ?? ?? (hex pattern)[/dim]")
        console.print("[dim]  0x401000 (address)[/dim]")
        console.print("[dim]  PlayerName (text)[/dim]")
        console.print()

        q = Prompt.ask("[cyan]Query[/cyan]").strip()
        if not q:
            return

        searcher = DeepSearch(self)
        console.print("[cyan]Searching...[/cyan]")
        results = searcher.search_all(q, max_results=200)

        if not results:
            console.print("[yellow]No results[/yellow]")
            return

        report = searcher.report()
        console.print(f"[green]Total: {report['total']}[/green]")
        console.print(f"[cyan]By layer: {report['by_layer']}[/cyan]")

        from rich.table import Table
        t = Table(title=f"Results for: {q}")
        t.add_column("#", style="dim", width=4)
        t.add_column("Layer", style="magenta", width=15)
        t.add_column("Address/File", style="green", width=18)
        t.add_column("Info", style="white")
        for i, r in enumerate(results[:50]):
            info = r.get("name") or r.get("pattern") or r.get("file") or r.get("bytes", "")[:40]
            addr = r.get("addr") or r.get("file", "")
            t.add_row(str(i), r["layer"], str(addr)[:18], str(info)[:60])
        console.print(t)

    # ============ VULNERABILITY SCANNER ============
    def cmd_vuln_scan(self):
        from core.vuln_scanner import VulnerabilityScanner

        console.print("[bold red]═══ VULNERABILITY SCANNER ═══[/bold red]")
        console.print("[dim]Scanning for: buffer overflow, format string, UAF, integer overflow...[/dim]")

        scanner = VulnerabilityScanner(self)
        with console.status("[cyan]Scanning...[/cyan]"):
            report = scanner.scan_all()

        console.print(f"\n[bold]Total findings: {report['total_findings']}[/bold]")
        console.print(f"[cyan]By type: {report['by_type']}[/cyan]")
        console.print(f"[red]By severity: {report['by_severity']}[/red]")

        from rich.table import Table
        t = Table(title="🔴 Top Findings")
        t.add_column("Severity", style="red", width=10)
        t.add_column("Type", style="yellow", width=22)
        t.add_column("Target", style="green")
        t.add_column("CWE", style="magenta", width=12)
        for f in report["findings"][:30]:
            sev_color = {"critical": "bold red", "high": "red", "medium": "yellow", "low": "cyan"}.get(f.get("severity", "low"), "white")
            target = f.get("api") or f.get("function") or f.get("addr") or "?"
            t.add_row(
                f"[{sev_color}]{f.get('severity', '?')}[/]",
                f.get("type", "?")[:22],
                str(target)[:40],
                f.get("cwe", "-"),
            )
        console.print(t)

        out = scanner.save()
        console.print(f"\n[green]Saved: {out}[/green]")

    # ============ SUSPICIOUS DETECTOR ============
    def cmd_suspicious_scan(self):
        from core.suspicious_detector import SuspiciousDetector

        console.print("[bold yellow]═══ SUSPICIOUS CODE DETECTOR ═══[/bold yellow]")
        console.print("[dim]Checking: anti-debug, anti-VM, injection, high entropy...[/dim]")

        detector = SuspiciousDetector(self)
        with console.status("[cyan]Scanning...[/cyan]"):
            report = detector.scan_all()

        console.print(f"\n[bold]Total findings: {report['total']}[/bold]")
        console.print(f"[yellow]By category: {report['by_category']}[/yellow]")
        console.print(f"[red]By severity: {report['by_severity']}[/red]")

        from rich.table import Table
        t = Table(title="🕵️  Findings")
        t.add_column("Category", style="yellow", width=20)
        t.add_column("Severity", style="red", width=10)
        t.add_column("Name", style="cyan")
        t.add_column("Address", style="green", width=18)
        for f in report["findings"][:30]:
            t.add_row(
                f.get("category", "?")[:20],
                f.get("severity", "?"),
                str(f.get("name", "?"))[:40],
                str(f.get("addr", "-"))[:18],
            )
        console.print(t)

        out = detector.save()
        console.print(f"\n[green]Saved: {out}[/green]")

    # ============ INJECTION ============
    def cmd_injection(self):
        from core.injection_engine import InjectionEngine

        if not self.pid:
            console.print("[red]No process attached[/red]")
            return

        engine = InjectionEngine(self)

        console.print("[bold red]═══ CODE INJECTION ═══[/bold red]")
        console.print("  [1] Inject DLL")
        console.print("  [2] Inject shellcode")
        console.print("  [3] Patch memory")
        console.print("  [4] Generate shellcode")
        console.print("  [5] Show available methods")
        console.print("  [0] Back")
        opt = Prompt.ask("[cyan]>>[/cyan]", default="0")

        if opt == "1":
            dll = Prompt.ask("[cyan]DLL path[/cyan]")
            result = engine.inject_dll(self.pid, dll)
            console.print(f"[green]{result}[/green]")
        elif opt == "2":
            hexcode = Prompt.ask("[cyan]Shellcode (hex)[/cyan]")
            result = engine.inject_shellcode(self.pid, hexcode)
            console.print(f"[green]{result}[/green]")
        elif opt == "3":
            addr = Prompt.ask("[cyan]Address (hex)[/cyan]")
            data = Prompt.ask("[cyan]Bytes (hex)[/cyan]")
            try:
                result = engine.patch_memory(self.pid, int(addr, 16), data)
                console.print(f"[green]{result}[/green]")
            except ValueError:
                console.print("[red]Invalid address[/red]")
        elif opt == "4":
            console.print("[cyan]Available shellcodes:[/cyan]")
            for k, v in engine.SHELLCODES.items():
                console.print(f"  {k}: {v}")
            kind = Prompt.ask("[cyan]Kind[/cyan]")
            code = engine.generate_shellcode(kind)
            console.print(f"[green]{code[:100]}...[/green]")
        elif opt == "5":
            for k, v in engine.METHODS.items():
                console.print(f"  [cyan]{k}[/cyan]: {v}")

    # ============ EXTENSIONS ============
    def cmd_extensions(self):
        from core.extension_system import ExtensionSystem

        ext = ExtensionSystem()

        console.print("[bold cyan]═══ EXTENSION SYSTEM ═══[/bold cyan]")
        console.print("  [1] List extensions")
        console.print("  [2] Load all")
        console.print("  [3] Create example")
        console.print("  [4] Reload")
        opt = Prompt.ask("[cyan]>>[/cyan]", default="1")

        if opt == "1":
            info = ext.list_all()
            console.print(f"[cyan]Available: {info['available']}[/cyan]")
            console.print(f"[cyan]Loaded: {info['loaded']}[/cyan]")
            console.print(f"[cyan]Commands: {info['registered_commands']}[/cyan]")
        elif opt == "2":
            results = ext.load_all()
            for r in results:
                console.print(f"  {r}")
        elif opt == "3":
            path = ext.create_example()
            console.print(f"[green]Created: {path}[/green]")
        elif opt == "4":
            results = ext.load_all()
            console.print(f"[green]Reloaded {len(results)} extensions[/green]")

    # Attach
    DXG.cmd_pdb = cmd_pdb
    DXG.cmd_rtti_namer = cmd_rtti_namer
    DXG.cmd_deep_search = cmd_deep_search
    DXG.cmd_vuln_scan = cmd_vuln_scan
    DXG.cmd_suspicious_scan = cmd_suspicious_scan
    DXG.cmd_injection = cmd_injection
    DXG.cmd_extensions = cmd_extensions

    return DXG
