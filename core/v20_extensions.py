"""
V20 Extensions - Ultimate Source Engine + Real Name Extraction
"""

def extend_dxg_v20(DXG, console, Prompt, DXG_ROOT):
    """Add v20 features"""

    # ============ REAL NAME EXTRACTION ============
    def cmd_extract_real_names(self):
        from source_engine.pipeline import SourceEngine

        console.print("[bold magenta]═══ REAL NAME EXTRACTION ═══[/bold magenta]")
        console.print("[dim]Extracts REAL function/class names from:[/dim]")
        console.print("[dim]  • RTTI vtables[/dim]")
        console.print("[dim]  • Debug strings (foo.cpp, function_name)[/dim]")
        console.print("[dim]  • Source file paths[/dim]")
        console.print("[dim]  • Demangled symbols[/dim]")
        console.print("")

        if not self.scanner:
            console.print("[red]No process attached[/red]")
            return

        # Get function addresses from symbols
        symbols = self.symbols or []
        console.print(f"[cyan]Found {len(symbols)} symbols[/cyan]")

        # Try to load RTTI classes
        rtti_classes = []
        try:
            from core.rtti_decoder import RTTIDecoder
            is_pe = self.proc_exe and self.proc_exe.lower().endswith(".exe")
            decoder = RTTIDecoder(self.scanner, is_pe=is_pe)
            if is_pe:
                rtti_classes = decoder.scan_msvc_rtti()
            else:
                rtti_classes = decoder.scan_itanian_rtti() if hasattr(decoder, "scan_itanian_rtti") else decoder.scan_itanium_rtti()
            console.print(f"[cyan]RTTI classes: {len(rtti_classes)}[/cyan]")
        except Exception as e:
            console.print(f"[yellow]RTTI: {e}[/yellow]")

        # Build function_addrs map (from symbols)
        function_addrs = {}
        for sym in symbols:
            addr = sym.get("addr")
            if addr:
                try:
                    a = int(addr, 16) if isinstance(addr, str) else addr
                    function_addrs[a] = a
                except (ValueError, TypeError):
                    pass

        # Build xrefs (from hook events — calls)
        xrefs = {}
        for evt in self.hook_events:
            if evt.get("type") == "call":
                # We have the target address
                target = evt.get("address")
                if target:
                    try:
                        a = int(target, 16) if isinstance(target, str) else target
                        # The backtrace[0] is the caller
                        bt = evt.get("backtrace", [])
                        if bt:
                            # Would need actual addresses; simplified
                            pass
                    except (ValueError, TypeError):
                        pass

        # Run pipeline
        engine = SourceEngine()
        console.print("\n[cyan]Discovering real names...[/cyan]")

        names = engine.discover_real_names(
            self.scanner,
            symbols=symbols,
            rtti_classes=rtti_classes,
            function_addrs=function_addrs,
            xrefs=xrefs,
        )

        report = engine.rtti_linker.report()

        console.print(f"\n[green]Found {report['total_names']} real names[/green]")
        console.print(f"[cyan]By source: {report['by_source']}[/cyan]\n")

        if report["names"]:
            from rich.table import Table
            t = Table(title="🎯 Real Names Discovered")
            t.add_column("#", style="dim", width=3)
            t.add_column("Address", style="cyan")
            t.add_column("Name", style="green")
            t.add_column("Source", style="yellow")
            t.add_column("Confidence", style="magenta")

            for i, n in enumerate(report["names"][:50], 1):
                conf = n.get("confidence", 0)
                conf_color = "green" if conf >= 0.85 else ("yellow" if conf >= 0.6 else "red")
                t.add_row(
                    str(i),
                    n.get("addr", "?")[:12],
                    str(n.get("name", "?"))[:40],
                    n.get("source", "?"),
                    f"[{conf_color}]{conf:.2f}[/{conf_color}]",
                )
            console.print(t)

        # Save
        import json
        path = DXG_ROOT / "reports" / "real_names.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
        console.print(f"\n[green]✓ Saved: {path}[/green]")

    # ============ RECOVER FUNCTION ============
    def cmd_recover_function(self):
        from source_engine.pipeline import SourceEngine

        console.print("[bold magenta]═══ SOURCE RECOVERY ═══[/bold magenta]")
        console.print("[dim]Uses REAL names when available[/dim]\n")

        if not self.scanner:
            console.print("[red]No process[/red]")
            return

        addr = Prompt.ask("[cyan]Function address (hex)[/cyan]")
        try:
            a = int(addr, 16)
        except ValueError:
            return

        size = Prompt.ask("[cyan]Size (bytes)[/cyan]", default="2048")
        try:
            n = int(size)
        except ValueError:
            n = 2048

        code = self.scanner.read(a, n)
        if not code:
            console.print("[red]Cannot read[/red]")
            return

        asm = self.dis.disasm(code, a, 200)

        # Discover real names first
        engine = SourceEngine()

        # Quick RTTI pass
        try:
            from core.rtti_decoder import RTTIDecoder
            is_pe = self.proc_exe and self.proc_exe.lower().endswith(".exe")
            decoder = RTTIDecoder(self.scanner, is_pe=is_pe)
            rtti = decoder.scan_msvc_rtti() if is_pe else decoder.scan_itanium_rtti()
            engine.rtti_linker.add_from_rtti(rtti)
        except Exception:
            pass

        if self.symbols:
            engine.rtti_linker.add_from_symbols(self.symbols)

        result = engine.process_function(asm, a)

        console.print(f"\n[green]✓ Name: {result['name']}[/green]")
        console.print(f"[cyan]  Source: {result['name_source']}[/cyan]")
        console.print(f"[cyan]  Confidence: {result['name_confidence']:.2f}[/cyan]")
        console.print(f"[dim]  Time: {result['elapsed']*1000:.0f}ms[/dim]\n")

        console.print("[bold yellow]📝 Recovered C:[/bold yellow]\n")
        for line in result["code"][:60]:
            console.print(f"[cyan]{line}[/cyan]")

        # Save
        out_dir = DXG_ROOT / "source_engine"
        out_dir.mkdir(parents=True, exist_ok=True)

        safe_name = "".join(c if c.isalnum() else "_" for c in result["name"])
        c_file = out_dir / f"{safe_name}_{a:x}.c"
        c_file.write_text("\n".join(result["code"]), encoding="utf-8")

        console.print(f"\n[green]✓ Saved: {c_file}[/green]")

    # ============ BATCH WITH REAL NAMES ============
    def cmd_batch_recovery(self):
        from source_engine.pipeline import SourceEngine

        console.print("[bold magenta]═══ BATCH RECOVERY (Real Names) ═══[/bold magenta]\n")

        if not self.scanner or not self.symbols:
            console.print("[red]Need: process + symbols[/red]")
            return

        limit = Prompt.ask("[cyan]How many?[/cyan]", default="10")
        try:
            limit = int(limit)
        except ValueError:
            limit = 10

        engine = SourceEngine()

        # Add real names sources
        try:
            from core.rtti_decoder import RTTIDecoder
            is_pe = self.proc_exe and self.proc_exe.lower().endswith(".exe")
            decoder = RTTIDecoder(self.scanner, is_pe=is_pe)
            rtti = decoder.scan_msvc_rtti() if is_pe else decoder.scan_itanium_rtti()
            engine.rtti_linker.add_from_rtti(rtti)
            console.print(f"[cyan]RTTI: {len(rtti)} classes[/cyan]")
        except Exception:
            pass

        engine.rtti_linker.add_from_symbols(self.symbols)
        console.print(f"[cyan]Symbols: {len(self.symbols)}[/cyan]\n")

        results = []
        for i, sym in enumerate(self.symbols[:limit]):
            addr = sym.get("addr")
            name = sym.get("name", f"FUNC_{i}")
            try:
                a = int(addr, 16) if isinstance(addr, str) else addr
            except (ValueError, TypeError):
                continue

            code = self.scanner.read(a, 2048)
            if not code:
                continue

            asm = self.dis.disasm(code, a, 100)
            result = engine.process_function(asm, a, name)
            results.append(result)

            source_icon = {
                "rtti": "🎯",
                "symbol": "🏷️",
                "magic_strings": "🔮",
                "source_file": "📄",
            }.get(result["name_source"], "💭")

            console.print(f"  {source_icon} {result['name'][:40]} ({result['name_source']})")

        if not results:
            return

        out_dir = DXG_ROOT / "source_engine" / f"batch_{int(__import__('time').time())}"
        final_dir = engine.save(results, out_dir)

        console.print(f"\n[green]✓ {len(results)} functions → {final_dir}[/green]")

    # ============ ADVANCED ANALYSIS ============
    def cmd_advanced_analysis(self):
        from source_engine.core.cfg_recovery import CFGRecovery
        from source_engine.core.struct_recovery import StructRecovery
        from source_engine.core.var_recovery import VariableRecovery

        console.print("[bold magenta]═══ ADVANCED ANALYSIS ═══[/bold magenta]\n")

        if not self.scanner:
            return

        addr = Prompt.ask("[cyan]Address (hex)[/cyan]")
        try:
            a = int(addr, 16)
        except ValueError:
            return

        code = self.scanner.read(a, 2048)
        asm = self.dis.disasm(code, a, 100)

        cfg_rec = CFGRecovery()
        cfg = cfg_rec.build_cfg(asm, a)
        stats = cfg_rec.stats(cfg)
        console.print(f"[cyan]CFG: {stats['blocks']} blocks, {stats['edges']} edges[/cyan]")

        instructions = cfg_rec.parse_asm(asm)
        var_rec = VariableRecovery()
        variables = var_rec.recover(instructions)
        var_rec.suggest_names()
        console.print(f"[cyan]Variables: {len(variables)}[/cyan]")

        struct_rec = StructRecovery()
        structs = struct_rec.recover(instructions)
        console.print(f"\n[cyan]Structs: {len(structs)}[/cyan]")
        if structs:
            console.print(struct_rec.to_c())

    # ============ EXPORT PROJECT ============
    def cmd_export_project(self):
        from source_engine.pipeline import SourceEngine

        console.print("[bold magenta]═══ EXPORT PROJECT ═══[/bold magenta]\n")

        if not self.scanner or not self.symbols:
            console.print("[red]Need process + symbols[/red]")
            return

        limit = Prompt.ask("[cyan]Max functions?[/cyan]", default="20")
        try:
            limit = int(limit)
        except ValueError:
            limit = 20

        engine = SourceEngine()

        if self.symbols:
            engine.rtti_linker.add_from_symbols(self.symbols)

        results = []
        for i, sym in enumerate(self.symbols[:limit]):
            addr = sym.get("addr")
            name = sym.get("name", f"FUNC_{i}")
            try:
                a = int(addr, 16) if isinstance(addr, str) else addr
            except (ValueError, TypeError):
                continue

            code = self.scanner.read(a, 4096)
            if not code:
                continue

            asm = self.dis.disasm(code, a, 150)
            result = engine.process_function(asm, a, name)
            results.append(result)

        out_dir = DXG_ROOT / "source_engine" / "project"
        final_dir = engine.save(results, out_dir, project_name="dxg_project")

        console.print(f"[green]✓ Project: {final_dir}[/green]")
        console.print(f"[green]✓ Files: {len(results)}[/green]")

    # Attach
    DXG.cmd_extract_real_names = cmd_extract_real_names
    DXG.cmd_recover_function = cmd_recover_function
    DXG.cmd_batch_recovery = cmd_batch_recovery
    DXG.cmd_advanced_analysis = cmd_advanced_analysis
    DXG.cmd_export_project = cmd_export_project

    return DXG
