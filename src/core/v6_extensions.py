"""
V6 Extensions - Complete Game Manager + Start button + Full Analysis
"""

def extend_dxg_v6(DXG, console, Prompt, DXG_ROOT):
    """Add v6 features"""

    # ============================================================
    # PREPARE GAME (no launch)
    # ============================================================
    def cmd_prepare_game(self):
        """Prepare a game: create folder, analyze exe, save config"""
        from core.game_manager import GameManager
        from core.exe_analyzer import EXEAnalyzer

        path = Prompt.ask("[cyan]  (.exe)[/cyan]").strip()
        if not path:
            return
        p = __import__("pathlib").Path(path)
        if not p.exists():
            console.print(f"[red] : {path}[/red]")
            return

        console.print(f"[bold magenta][*]  ...[/bold magenta]")
        gm = GameManager()
        folder = gm.get_game_folder(path)
        console.print(f"[green][+] : {folder}[/green]")

        # Analyze exe
        try:
            analyzer = EXEAnalyzer(path)
            analyzer.load()
            info = analyzer.analyze()
            gm.save_analysis(path, "exe_analysis.json", info)
            console.print(f"[green][+] : {info.get('type')}[/green]")
            console.print(f"[green][+] : {info.get('size', 0):,}[/green]")
            console.print(f"[green][+] Sections: {len(info.get('sections', []))}[/green]")
            console.print(f"[green][+] Imports: {len(info.get('imports', []))}[/green]")
            console.print(f"[green][+] Exports: {len(info.get('exports', []))}[/green]")
        except Exception as e:
            console.print(f"[red]: {e}[/red]")

        # Save config
        gm.save_config(path, {
            "game_name": p.stem,
            "exe_path": str(p.resolve()),
            "prepared": True,
        })

        # Save current
        self.prepared_exe = str(p)
        self.prepared_folder = str(folder)

        console.print(f"\n[bold green]✓  ![/bold green]")
        console.print(f"   [31] ")

    # ============================================================
    # START BUTTON
    # ============================================================
    def cmd_start_game(self):
        """START the prepared game and run everything"""
        from core.start_controller import StartController
        from core.call_tree import CallTreeBuilder
        from core.code_injector import CodeInjector
        from core.dll_analyzer import DLLAnalyzer
        from core.rtti_decoder import RTTIDecoder
        from core.function_enumerator import FunctionEnumerator
        from core.game_manager import GameManager

        if not getattr(self, "prepared_exe", None):
            console.print("[yellow][!]    .  [30] [/yellow]")
            # Maybe try to prepare now
            path = Prompt.ask("[cyan] [/cyan]").strip()
            if not path:
                return
            self.prepared_exe = path

        exe_path = self.prepared_exe
        gm = GameManager()
        folder = gm.get_game_folder(exe_path)

        console.print(f"\n[bold green]═══ START ═══[/bold green]")
        console.print(f"[cyan]: {exe_path}[/cyan]")
        console.print(f"[cyan]: {folder}[/cyan]\n")

        # Use StartController
        sc = StartController(console=console)
        prep = sc.prepare(exe_path)
        if "error" in prep:
            console.print(f"[red]{prep['error']}[/red]")
            return

        # Start!
        result = sc.start(on_message=lambda m: console.print(f"[dim]{m}[/dim]"))
        if "error" in result:
            console.print(f"[red]{result['error']}[/red]")
            return

        self.pid = result["pid"]
        self.proc_name = __import__("pathlib").Path(exe_path).stem
        self.proc_exe = exe_path
        self.scanner = sc.scanner
        self.frida = sc.frida

        console.print(f"[bold green]✓   (PID {self.pid})[/bold green]")

        # ===== Auto-run full analysis =====
        console.print("\n[bold magenta]═══    ═══[/bold magenta]")

        # 1. Inject all hooks
        try:
            injector = CodeInjector(self.frida, console)
            console.print("[cyan][1/6]  ...[/cyan]")
            inject_result = injector.inject_all(self.proc_name, self.pid)
            console.print(f"[green]  ✓ {sum(1 for v in inject_result.values() if v == 'OK')}/6 [/green]")
        except Exception as e:
            console.print(f"[yellow]: {e}[/yellow]")

        # 2. Enumerate functions
        try:
            console.print("[cyan][2/6]  ...[/cyan]")
            enumerator = FunctionEnumerator(self.dis)
            found = enumerator.heuristic_scan(self.scanner, max_regions=15)
            enumerator.deduplicate()
            stats = enumerator.stats()
            console.print(f"[green]  ✓ {stats['total']} [/green]")
            gm.save_analysis(exe_path, "functions.json", enumerator.functions)
        except Exception as e:
            console.print(f"[yellow]: {e}[/yellow]")

        # 3. RTTI
        try:
            console.print("[cyan][3/6]  RTTL...[/cyan]")
            is_pe = exe_path.lower().endswith(".exe")
            rtti = RTTIDecoder(self.scanner, is_pe=is_pe)
            if is_pe:
                classes = rtti.scan_msvc_rtti()
            else:
                classes = rtti.scan_itanium_rtti()
            vtables = rtti.scan_vtables()
            console.print(f"[green]  ✓ {len(classes)} class, {len(vtables)} vtable[/green]")
            gm.save_analysis(exe_path, "rtti.json", {
                "classes": classes,
                "vtables": vtables,
            })
        except Exception as e:
            console.print(f"[yellow]RTTI: {e}[/yellow]")

        # 4. DLL analysis
        try:
            console.print("[cyan][4/6]  DLLs...[/cyan]")
            import psutil
            proc = psutil.Process(self.pid)
            dll_paths = []
            for m in proc.memory_maps():
                p = m.path
                if p.lower().endswith(".dll"):
                    dll_paths.append(p)
            dll_paths = list(set(dll_paths))
            if dll_paths:
                dll_an = DLLAnalyzer()
                summary = dll_an.analyze_all_dlls(dll_paths, folder,
                                                  progress_cb=lambda m: console.print(f"[dim]{m}[/dim]"))
                console.print(f"[green]  ✓ {summary['analyzed']} DLL[/green]")
            else:
                console.print("[dim]    DLLs[/dim]")
        except Exception as e:
            console.print(f"[yellow]DLL: {e}[/yellow]")

        # 5. Live info panel
        console.print("[cyan][5/6]   [/cyan]")
        console.print(f"[green]  : [/green]")
        console.print(f"[green]  : {folder}[/green]")

        # 6. Save session info
        console.print("[cyan][6/6]   [/cyan]")
        session_info = {
            "started": __import__("time").time(),
            "exe": exe_path,
            "pid": self.pid,
            "folder": str(folder),
        }
        gm.save_analysis(exe_path, "last_session.json", session_info)

        console.print("\n[bold green]═══     ═══[/bold green]")
        console.print("\n[bold yellow]:[/bold yellow]")
        console.print("  [32]   +   ")
        console.print("  [33]   ")
        console.print("  [34]   ")
        console.print("  [35]  ")

    # ============================================================
    # STOP
    # ============================================================
    def cmd_stop_game(self):
        """Stop game and save everything"""
        from core.game_manager import GameManager
        from core.call_tree import CallTreeBuilder

        gm = GameManager()
        folder = gm.get_game_folder(self.prepared_exe) if getattr(self, "prepared_exe", None) else None

        console.print("[bold magenta][*]  ...[/bold magenta]")

        # Stop Frida
        try:
            self.frida.detach()
        except Exception:
            pass

        # Build call tree
        if self.hook_events and folder:
            console.print("[cyan]  ...[/cyan]")
            builder = CallTreeBuilder()
            builder.build_from_hook_events(self.hook_events)
            builder.export_json(folder / "call_trees" / "call_tree.json")
            builder.export_dot(folder / "call_trees" / "call_graph.dot")
            builder.export_mermaid(folder / "call_trees" / "call_graph.md")
            console.print(f"[green]✓ {len(builder.flat_calls)} [/green]")

        # Save hooks
        if folder:
            gm.save_analysis(self.prepared_exe, "hooks.json", self.hook_events)
            gm.save_analysis(self.prepared_exe, "clicks.json", self.click_log)

        console.print("[green]✓  [/green]")
        console.print(f"[cyan]: {folder}[/cyan]")

    # ============================================================
    # CALL TREE
    # ============================================================
    def cmd_show_call_tree(self):
        """Show call tree of current session"""
        from core.call_tree import CallTreeBuilder

        if not self.hook_events:
            console.print("[yellow]   hooks[/yellow]")
            return

        builder = CallTreeBuilder()
        builder.build_from_hook_events(self.hook_events)
        data = builder.to_dict()

        console.print(f"[cyan]: {data['function_count']}[/cyan]")
        console.print(f"[cyan]: {len(data['roots'])}[/cyan]")
        console.print(f"[cyan]: {len(data['flat_calls'])}[/cyan]\n")

        # Top 20 most used
        top = sorted(data["flat_calls"], key=lambda x: -x["count"])[:20]
        console.print("[bold] 20 :[/bold]")
        for c in top:
            console.print(f"  {c['caller']} → {c['callee']}  ({c['count']}x)")

    # ============================================================
    # CLEAN CODE
    # ============================================================
    def cmd_clean_code(self):
        """Clean decompiled code"""
        from core.code_cleaner import CodeCleaner
        from core.game_manager import GameManager

        if not getattr(self, "prepared_exe", None):
            console.print("[red]  [/red]")
            return

        gm = GameManager()
        folder = gm.get_game_folder(self.prepared_exe)

        decompiled = folder / "source" / "decompiled"
        if not decompiled.exists():
            console.print("[yellow]    [/yellow]")
            console.print(f"[dim] [18]   Ghidra[/dim]")
            return

        cleaned = folder / "source" / "cleaned"
        cleaner = CodeCleaner()
        results = cleaner.clean_directory(decompiled, cleaned)

        console.print(f"[green]✓ {len(results)}  [/green]")
        console.print(f"[cyan]: {cleaned}[/cyan]")

    # ============================================================
    # LIVE INFO
    # ============================================================
    def cmd_live_info(self):
        """Show live info about running game"""
        if not self.pid:
            console.print("[yellow]   [/yellow]")
            return
        try:
            import psutil
            proc = psutil.Process(self.pid)
            console.print(f"[cyan]PID: {proc.pid}[/cyan]")
            console.print(f"[cyan]Name: {proc.name()}[/cyan]")
            console.print(f"[cyan]Status: {proc.status()}[/cyan]")
            console.print(f"[cyan]Threads: {proc.num_threads()}[/cyan]")
            console.print(f"[cyan]Memory: {proc.memory_info().rss / 1024 / 1024:.1f} MB[/cyan]")
            console.print(f"[cyan]CPU: {proc.cpu_percent()}%[/cyan]")
            console.print(f"[cyan]Hook events: {len(self.hook_events)}[/cyan]")
            console.print(f"[cyan]Clicks: {len(self.click_log)}[/cyan]")
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    # ============================================================
    # LIST GAMES
    # ============================================================
    def cmd_list_games(self):
        """List all prepared games"""
        from core.game_manager import GameManager

        gm = GameManager()
        games = gm.list_games()
        if not games:
            console.print("[yellow]   [/yellow]")
            return

        from rich.table import Table
        t = Table(title=" ")
        t.add_column("#", style="cyan")
        t.add_column("", style="magenta")
        t.add_column("", overflow="fold")
        t.add_column(" ", style="green")
        for i, g in enumerate(games):
            t.add_row(str(i), g["name"], g["exe"][:60], g.get("last_run", "")[:16])
        console.print(t)

        # Allow picking
        idx = Prompt.ask("[green]   ( Enter )[/green]", default="")
        if idx.isdigit() and int(idx) < len(games):
            self.prepared_exe = games[int(idx)]["exe"]
            console.print(f"[green]✓ : {self.prepared_exe}[/green]")
            console.print("[cyan] [31] [/cyan]")

    # Attach
    DXG.cmd_prepare_game = cmd_prepare_game
    DXG.cmd_start_game = cmd_start_game
    DXG.cmd_stop_game = cmd_stop_game
    DXG.cmd_show_call_tree = cmd_show_call_tree
    DXG.cmd_clean_code = cmd_clean_code
    DXG.cmd_live_info = cmd_live_info
    DXG.cmd_list_games = cmd_list_games

    return DXG
