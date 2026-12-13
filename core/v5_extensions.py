"""
V5 Extensions - Launcher + Live Recording + Deep Analysis + Ghidra
"""

def extend_dxg_v5(DXG, console, Prompt, DXG_ROOT):
    """Add v5 features"""

    def cmd_launch_and_analyze(self):
        """Launch game + start everything automatically"""
        from core.launcher import GameLauncher
        from core.live_recorder import LiveRecorder
        from core.exe_analyzer import EXEAnalyzer
        from core.function_enumerator import FunctionEnumerator
        from core.deep_extractor import DeepExtractor
        from core.timeline import Timeline
        from core.scanner import MemoryScanner

        path = Prompt.ask("[cyan]Path to game exe[/cyan]").strip()
        if not path:
            return
        if not __import__("pathlib").Path(path).exists():
            console.print(f"[red]File not found: {path}[/red]")
            return

        # ===== 1. Analyze exe =====
        console.print("[bold magenta][*] Analyzing exe...[/bold magenta]")
        try:
            analyzer = EXEAnalyzer(path)
            analyzer.load()
            exe_info = analyzer.analyze()
            analyzer.save_report("exe_analysis.json")
            console.print(f"[green][+] Type: {exe_info.get('type')}[/green]")
            console.print(f"[green][+] Size: {exe_info.get('size', 0):,} bytes[/green]")
            console.print(f"[green][+] SHA256: {exe_info.get('sha256', '')[:16]}...[/green]")
            sections = exe_info.get("sections", [])
            console.print(f"[green][+] Sections: {len(sections)}[/green]")
            imports = exe_info.get("imports", [])
            console.print(f"[green][+] Imported DLLs: {len(imports)}[/green]")
            ascii_strings = exe_info.get("ascii_strings", [])
            console.print(f"[green][+] ASCII strings: {len(ascii_strings)}[/green]")
        except Exception as e:
            console.print(f"[red]Analyzer error: {e}[/red]")
            return

        # ===== 2. Launch =====
        console.print("[bold yellow][*] Launching game...[/bold yellow]")
        launcher = GameLauncher(callback=lambda m: console.print(f"[dim]{m}[/dim]"))
        try:
            pid = launcher.launch(path)
        except Exception as e:
            console.print(f"[red]Launch failed: {e}[/red]")
            return

        self.pid = pid
        self.proc_name = __import__("pathlib").Path(path).stem
        self.proc_exe = path

        # ===== 3. Attach scanner =====
        try:
            self.scanner = MemoryScanner(pid)
            self.scanner.open()
            console.print("[green][+] Memory handle OK[/green]")
        except Exception as e:
            console.print(f"[red]Scanner error: {e}[/red]")
            return

        # ===== 4. Frida =====
        try:
            self.frida.attach(pid)
            console.print("[green][+] Frida attached[/green]")
        except Exception as e:
            console.print(f"[yellow]Frida: {e}[/yellow]")

        # ===== 5. Live recorder =====
        recorder = LiveRecorder(scanner=self.scanner, frida_engine=self.frida, interval=3)
        recorder.start()
        console.print("[green][+] Live recording STARTED[/green]")

        # ===== 6. Deep extraction =====
        console.print("[bold magenta][*] Deep extraction...[/bold magenta]")
        try:
            extractor = DeepExtractor(self.scanner, pid, self.proc_name)
            extractor.extract_all(progress_cb=lambda m: console.print(f"[dim]{m}[/dim]"))
            path_saved = extractor.save()
            console.print(f"[green][+] Saved: {path_saved}[/green]")
        except Exception as e:
            console.print(f"[yellow]Extractor: {e}[/yellow]")

        # ===== 7. Function enumeration =====
        console.print("[bold magenta][*] Enumerating functions...[/bold magenta]")
        try:
            enumerator = FunctionEnumerator(self.dis)
            enumerator.from_symbols(self.symbols or [])
            found = enumerator.heuristic_scan(self.scanner, max_regions=15)
            enumerator.deduplicate()
            stats = enumerator.stats()
            console.print(f"[green][+] Functions: {stats}[/green]")
            enumerator.save()
        except Exception as e:
            console.print(f"[yellow]Enumerator: {e}[/yellow]")

        # ===== 8. Live control loop =====
        console.print("\n[bold yellow]═══ GAME RUNNING — Live Control ═══[/bold yellow]")
        console.print("Commands: [s]tats | [e]xport | [h]ook | [q]uit game")

        while launcher.is_running():
            try:
                cmd = Prompt.ask("[green]>>[/green]", default="s").strip().lower()
            except (EOFError, KeyboardInterrupt):
                break

            if cmd == "s":
                stats = recorder.get_stats()
                console.print(f"[cyan]Duration: {stats['duration']:.1f}s[/cyan]")
                console.print(f"[cyan]Snapshots: {stats['snapshots']}[/cyan]")
                console.print(f"[cyan]Events: {stats['events']}[/cyan]")
            elif cmd == "e":
                recorder.stop()
                recorder.start()
                console.print("[green][+] Snapshot exported[/green]")
            elif cmd == "h":
                try:
                    self.frida.load_hook("source_extractor.js",
                                         {"MODULE": self.proc_name, "ADDRESS": ""})
                    console.print("[green][+] Hook active[/green]")
                except Exception as e:
                    console.print(f"[red]{e}[/red]")
            elif cmd == "q":
                break

        # ===== 9. Save all =====
        console.print("[bold magenta][*] Game ended — saving...[/bold magenta]")
        result = recorder.stop()
        console.print(f"[green][+] Session: {result.get('session')}[/green]")
        console.print(f"[green][+] Stats: {result.get('stats')}[/green]")

        try:
            self.cmd_export()
        except Exception as e:
            console.print(f"[yellow]Export: {e}[/yellow]")

    def cmd_decompile_with_ghidra(self):
        """Decompile exe with Ghidra"""
        from core.ghidra_bridge import GhidraBridge

        if not self.proc_exe:
            console.print("[red]No exe — pick a game first[/red]")
            return

        bridge = GhidraBridge()
        status = bridge.status()
        console.print(f"[cyan]Ghidra: {status}[/cyan]")

        if not status["available"]:
            console.print("[yellow][!] Ghidra not found[/yellow]")
            console.print("[yellow]    Place Ghidra in: DXG/tools/ghidra/ghidra_X.X_PUBLIC/[/yellow]")
            return

        console.print("[bold magenta][*] Decompiling (may take minutes)...[/bold magenta]")
        result = bridge.decompile(self.proc_exe)
        if "error" in result:
            console.print(f"[red]{result['error']}[/red]")
            return
        console.print(f"[green][+] Elapsed: {result.get('elapsed')}s[/green]")
        console.print(f"[green][+] Output: {result.get('output_dir')}[/green]")
        console.print(f"[green][+] Files: {len(result.get('output_files', []))}[/green]")

    def cmd_decompile_retdec(self):
        """Decompile with RetDec"""
        from core.retdec_bridge import RetDecBridge

        if not self.proc_exe:
            console.print("[red]No exe[/red]")
            return
        bridge = RetDecBridge()
        status = bridge.status()
        console.print(f"[cyan]RetDec: {status}[/cyan]")
        if not status["available"]:
            console.print("[yellow][!] RetDec not found[/yellow]")
            console.print("[yellow]    Place in: DXG/tools/retdec/[/yellow]")
            return
        console.print("[*] Running RetDec...")
        result = bridge.decompile(self.proc_exe)
        console.print(f"[green][+] {result}[/green]")

    def cmd_decompile_fusion(self):
        """Fuse Ghidra + RetDec"""
        from core.ghidra_bridge import GhidraBridge
        from core.retdec_bridge import RetDecBridge
        from core.decompiler_fusion import DecompilerFusion

        if not self.proc_exe:
            console.print("[red]No exe[/red]")
            return

        fusion = DecompilerFusion(GhidraBridge(), RetDecBridge())
        console.print("[bold magenta][*] Running BOTH decompilers...[/bold magenta]")
        results = fusion.run_both(self.proc_exe)
        console.print(f"[green][+] Ghidra: {'OK' if results['ghidra'] and 'error' not in results['ghidra'] else 'FAIL'}[/green]")
        console.print(f"[green][+] RetDec: {'OK' if results['retdec'] and 'error' not in results['retdec'] else 'FAIL'}[/green]")

        g_dir = DXG_ROOT / "decompiled" / "ghidra"
        r_dir = DXG_ROOT / "decompiled" / "retdec"
        if g_dir.exists() and r_dir.exists():
            fused = fusion.fuse_all(g_dir, r_dir)
            console.print(f"[green][+] Fused: {fused['total_fused']} functions[/green]")

    def cmd_deep_extract(self):
        """Run deep extraction"""
        from core.deep_extractor import DeepExtractor

        if not self.scanner:
            console.print("[red]No process attached[/red]")
            return

        extractor = DeepExtractor(self.scanner, self.pid, self.proc_name)
        extractor.extract_all(progress_cb=lambda m: console.print(f"[dim]{m}[/dim]"))
        path = extractor.save()
        console.print(f"[green][+] Saved: {path}[/green]")

    def cmd_launch_simple(self):
        """Quick launch"""
        from core.launcher import GameLauncher
        from core.scanner import MemoryScanner

        path = Prompt.ask("[cyan]Path to exe[/cyan]").strip()
        if not path:
            return
        launcher = GameLauncher(callback=lambda m: console.print(f"[dim]{m}[/dim]"))
        try:
            pid = launcher.launch(path)
            console.print(f"[green][+] Launched: PID {pid}[/green]")
            self.pid = pid
            self.proc_name = __import__("pathlib").Path(path).stem
            self.proc_exe = path
            self.scanner = MemoryScanner(pid)
            self.scanner.open()
            console.print("[green][+] Attached[/green]")
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    def cmd_stats(self):
        """Live statistics"""
        if not self.scanner:
            console.print("[red]No process[/red]")
            return
        regions = self.scanner.list_regions()
        console.print(f"[cyan]PID: {self.pid}[/cyan]")
        console.print(f"[cyan]Process: {self.proc_name}[/cyan]")
        console.print(f"[cyan]Regions: {len(regions)}[/cyan]")
        console.print(f"[cyan]Total size: {sum(r['size'] for r in regions):,} bytes[/cyan]")
        console.print(f"[cyan]Symbols: {len(self.symbols)}[/cyan]")
        console.print(f"[cyan]Hook events: {len(self.hook_events)}[/cyan]")
        console.print(f"[cyan]Click log: {len(self.click_log)}[/cyan]")

    # Attach all methods
    DXG.cmd_launch_and_analyze = cmd_launch_and_analyze
    DXG.cmd_decompile_with_ghidra = cmd_decompile_with_ghidra
    DXG.cmd_decompile_retdec = cmd_decompile_retdec
    DXG.cmd_decompile_fusion = cmd_decompile_fusion
    DXG.cmd_deep_extract = cmd_deep_extract
    DXG.cmd_launch_simple = cmd_launch_simple
    DXG.cmd_stats = cmd_stats

    return DXG
