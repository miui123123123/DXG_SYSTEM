"""
V15 Extensions - All advanced features
"""

def extend_dxg_v15(DXG, console, Prompt, DXG_ROOT):
    """Add v15 features"""

    # ============ DEBUGGER ============
    def cmd_debugger(self):
        from advanced.debugger import Debugger
        if not self.pid:
            console.print("[red]No process attached[/red]")
            return

        dbg = Debugger()
        r = dbg.attach(self.pid)
        console.print(f"[cyan]{r}[/cyan]")

        while True:
            console.print("\n[bold cyan]═══ DEBUGGER ═══[/bold cyan]")
            console.print("  [r] Run    [p] Pause   [s] Step")
            console.print("  [b] Set BP [l] List BP [d] Delete BP")
            console.print("  [g] Registers   [q] Quit")

            choice = Prompt.ask("[cyan]dbg>[/cyan]", default="q").strip().lower()

            if choice == "r":
                dbg.run()
                console.print("[green]Running[/green]")
            elif choice == "p":
                dbg.pause()
                console.print("[yellow]Paused[/yellow]")
            elif choice == "s":
                dbg.step_into()
                console.print("[cyan]Stepped[/cyan]")
            elif choice == "b":
                addr = Prompt.ask("Address (hex)")
                try:
                    dbg.set_breakpoint(int(addr, 16))
                    console.print(f"[green]BP @ {addr}[/green]")
                except ValueError:
                    console.print("[red]Invalid[/red]")
            elif choice == "l":
                for bp in dbg.list_breakpoints():
                    console.print(f"  {hex(bp['addr'])}  {bp['type']}")
            elif choice == "d":
                addr = Prompt.ask("Address")
                try:
                    dbg.remove_breakpoint(int(addr, 16))
                    console.print("[green]Removed[/green]")
                except ValueError:
                    pass
            elif choice == "g":
                regs = dbg.get_registers()
                for k, v in regs.items():
                    console.print(f"  {k} = {v}")
            elif choice == "q":
                dbg.detach()
                break

    # ============ TYPE RECOVERY ============
    def cmd_type_recovery(self):
        from advanced.type_recovery import TypeRecovery
        if not self.scanner:
            console.print("[red]No process[/red]")
            return

        addr = Prompt.ask("[cyan]Function address (hex)[/cyan]")
        try:
            a = int(addr, 16)
        except ValueError:
            console.print("[red]Invalid[/red]")
            return

        code = self.scanner.read(a, 1024)
        asm = self.dis.disasm(code, a, 100)

        tr = TypeRecovery()
        result = tr.analyze_function(asm)

        console.print(f"\n[bold]Args:[/bold] {result['args']}")
        console.print(f"[bold]Return:[/bold] {result['return']}")
        console.print(f"[bold]Locals:[/bold]")
        for k, v in result["locals"].items():
            console.print(f"  {k}: {v}")

        struct = tr.infer_struct(asm)
        console.print(f"\n[bold]Inferred struct:[/bold]")
        console.print(f"[dim]{struct}[/dim]")

    # ============ STEALTH ============
    def cmd_stealth(self):
        from advanced.stealth_mode import StealthMode
        s = StealthMode()

        console.print("[bold cyan]═══ STEALTH MODE ═══[/bold cyan]")
        console.print("  [1] Enable all")
        console.print("  [2] Show techniques")
        console.print("  [3] Generate Frida script")
        console.print("  [4] Disable")

        opt = Prompt.ask("[cyan]>>[/cyan]", default="1")

        if opt == "1":
            r = s.enable()
            console.print(f"[green]{r}[/green]")
        elif opt == "2":
            for t in s.techniques:
                console.print(f"  ✓ {t}")
        elif opt == "3":
            script = s.generate_stealth_script()
            console.print(f"[green]Script generated ({len(script)} chars)[/green]")
            # Load into frida
            if self.frida and self.frida.session:
                try:
                    self.frida.session.create_script(script).load()
                    console.print("[green]Loaded into Frida[/green]")
                except Exception as e:
                    console.print(f"[red]{e}[/red]")
        elif opt == "4":
            s.disable()

    # ============ KERNEL READER ============
    def cmd_kernel_read(self):
        from advanced.kernel_reader import KernelReader
        if not self.pid:
            console.print("[red]No PID[/red]")
            return

        kr = KernelReader(self.pid)
        kr.enable_debug_privilege()
        kr.open_with_full_access()

        console.print(f"[green]{kr.report()}[/green]")

        addr = Prompt.ask("[cyan]Address (hex)[/cyan]")
        size = Prompt.ask("[cyan]Size[/cyan]", default="64")
        try:
            a = int(addr, 16)
            n = int(size)
            data = kr.read(a, n)
            console.print(f"[green]Read {len(data)} bytes:[/green]")
            console.print(f"[dim]{data.hex()}[/dim]")
        except ValueError:
            pass

        kr.close()

    # ============ BINARY DIFF ============
    def cmd_binary_diff(self):
        from advanced.binary_diff import BinaryDiff
        bd = BinaryDiff()

        file_a = Prompt.ask("[cyan]File A path[/cyan]")
        file_b = Prompt.ask("[cyan]File B path[/cyan]")

        import pathlib
        if not pathlib.Path(file_a).exists() or not pathlib.Path(file_b).exists():
            console.print("[red]File not found[/red]")
            return

        result = bd.compare_files(file_a, file_b)

        console.print(f"\n[cyan]Size A: {result['size_a']}[/cyan]")
        console.print(f"[cyan]Size B: {result['size_b']}[/cyan]")
        console.print(f"[cyan]Size diff: {result['size_diff']}[/cyan]")
        console.print(f"[cyan]Blocks changed: {result['blocks_changed']}[/cyan]")
        console.print(f"[cyan]Identical: {result['identical']}[/cyan]")

        bd.save_report(result)

    # ============ REMOTE DEBUG ============
    def cmd_remote_server(self):
        from advanced.remote_debug import RemoteDebugServer
        port = Prompt.ask("[cyan]Port[/cyan]", default="9999")
        try:
            srv = RemoteDebugServer(self, port=int(port))
            r = srv.start()
            console.print(f"[green]{r}[/green]")
            console.print("[dim]Press Enter to stop...[/dim]")
            input()
            srv.stop()
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    # ============ SCRIPT IDE ============
    def cmd_script_ide(self):
        from advanced.script_ide import ScriptIDE
        ide = ScriptIDE(self)

        console.print("[bold cyan]═══ SCRIPT IDE ═══[/bold cyan]")
        console.print("  [1] List scripts")
        console.print("  [2] New script")
        console.print("  [3] Run script")
        console.print("  [4] Delete script")
        console.print("  [5] Templates")

        opt = Prompt.ask("[cyan]>>[/cyan]", default="1")

        if opt == "1":
            for s in ide.list_scripts():
                console.print(f"  {s}")
        elif opt == "2":
            name = Prompt.ask("Name")
            r = ide.new_script(name)
            console.print(f"[green]{r}[/green]")
        elif opt == "3":
            name = Prompt.ask("Script name (without .py)")
            r = ide.run_script(name)
            console.print(f"[cyan]{r.get('output', '')}[/cyan]")
            if r.get("traceback"):
                console.print(f"[red]{r['traceback']}[/red]")
        elif opt == "4":
            name = Prompt.ask("Name")
            ide.delete_script(name)
        elif opt == "5":
            for name, code in ide.templates().items():
                console.print(f"\n[bold cyan]── {name} ──[/bold cyan]")
                console.print(f"[dim]{code}[/dim]")

    # ============ AUTO DOCS ============
    def cmd_auto_docs(self):
        from advanced.auto_docs import AutoDocs
        d = AutoDocs(self)
        md = d.generate_markdown()
        html = d.generate_html()
        console.print(f"[green]Markdown: {md}[/green]")
        console.print(f"[green]HTML: {html}[/green]")

    # ============ SHELLCODE GEN ============
    def cmd_shellcode(self):
        from advanced.shellcode_gen import ShellcodeGen
        gen = ShellcodeGen()

        console.print("[cyan]Templates:[/cyan]")
        for t in gen.list_templates():
            console.print(f"  {t}")

        name = Prompt.ask("[cyan]Template[/cyan]")
        code = gen.generate(name)
        if code:
            console.print(f"[green]Shellcode ({len(code)} bytes):[/green]")
            console.print(f"[dim]{code.hex()}[/dim]")

    # ============ EXPLOIT BUILDER ============
    def cmd_exploit_builder(self):
        from advanced.exploit_builder import ExploitBuilder
        eb = ExploitBuilder()

        console.print("  [1] Buffer overflow")
        console.print("  [2] Format string")
        console.print("  [3] ROP chain")

        opt = Prompt.ask("[cyan]>>[/cyan]", default="1")

        if opt == "1":
            offset = int(Prompt.ask("Offset", default="64"))
            r = eb.buffer_overflow_template(offset)
            console.print(f"[green]{r['desc']}[/green]")
            console.print(f"[cyan]Payload size: {len(r['payload'])}[/cyan]")
        elif opt == "2":
            r = eb.format_string_template()
            console.print(f"[green]Payload: {r['payload']}[/green]")
        elif opt == "3":
            r = eb.rop_chain_template([])
            console.print(f"[green]{r}[/green]")

    # ============ EXTENSION STORE ============
    def cmd_ext_store(self):
        from advanced.extension_store import ExtensionStore
        store = ExtensionStore()

        console.print("  [1] List")
        console.print("  [2] Search")
        console.print("  [3] Install")
        console.print("  [4] Stats")

        opt = Prompt.ask("[cyan]>>[/cyan]", default="1")

        if opt == "1":
            for e in store.list_all():
                console.print(f"  {e['name']} v{e['version']} by {e['author']}")
        elif opt == "2":
            q = Prompt.ask("Query")
            for e in store.search(q):
                console.print(f"  {e['name']}: {e['description']}")
        elif opt == "3":
            name = Prompt.ask("Name")
            r = store.install(name)
            console.print(f"[green]{r}[/green]")
        elif opt == "4":
            console.print(f"[cyan]{store.stats()}[/cyan]")

    # Attach all
    DXG.cmd_debugger = cmd_debugger
    DXG.cmd_type_recovery = cmd_type_recovery
    DXG.cmd_stealth = cmd_stealth
    DXG.cmd_kernel_read = cmd_kernel_read
    DXG.cmd_binary_diff = cmd_binary_diff
    DXG.cmd_remote_server = cmd_remote_server
    DXG.cmd_script_ide = cmd_script_ide
    DXG.cmd_auto_docs = cmd_auto_docs
    DXG.cmd_shellcode = cmd_shellcode
    DXG.cmd_exploit_builder = cmd_exploit_builder
    DXG.cmd_ext_store = cmd_ext_store

    return DXG
