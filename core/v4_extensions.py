"""
V4 Extensions - Main Hunter + RTTI + FLIRT + Bindiff + Binder + Reconstructor + Obfuscation
"""

def extend_dxg_v4(DXG, console, Prompt, DXG_ROOT):
    """Add v4 features to DXG class"""

    def cmd_hunt_main(self):
        from core.main_hunter import MainHunter
        from core.source_reconstructor import SourceReconstructor

        console.print("[bold magenta][*] Hunting for main()...[/bold magenta]")
        hunter = MainHunter(self.scanner, self.proc_name, self.proc_exe)

        if self.proc_exe and self.proc_exe.lower().endswith(".exe"):
            results = hunter.hunt_pe_main()
        else:
            results = hunter.hunt_elf_main()

        for r in results[:20]:
            console.print(f"  {r}")

        strings = hunter.extract_rodata_strings()
        console.print(f"[green][+] Found {len(strings)} strings[/green]")

        if hunter.main_addr:
            main_bytes = hunter.read_main()
            if main_bytes:
                console.print(f"[green][+] Main @ 0x{hunter.main_addr:x} ({len(main_bytes)} bytes)[/green]")
                recon = SourceReconstructor(self.dis)
                pseudo = recon.reconstruct_with_types(main_bytes, hunter.main_addr, "main")
                path = recon.save_source(pseudo, f"main_{hunter.main_addr:x}.c")
                console.print(f"[green][+] Source saved: {path}[/green]")

        self.export.save("main_hunt.json", hunter.report())

    def cmd_rtti(self):
        from core.rtti_decoder import RTTIDecoder

        console.print("[bold magenta][*] Decoding RTTI...[/bold magenta]")
        is_pe = self.proc_exe and self.proc_exe.lower().endswith(".exe")
        decoder = RTTIDecoder(self.scanner, is_pe=is_pe)

        if is_pe:
            classes = decoder.scan_msvc_rtti()
        else:
            classes = decoder.scan_itanium_rtti()

        vtables = decoder.scan_vtables()

        console.print(f"[green][+] Classes: {len(classes)}[/green]")
        console.print(f"[green][+] Vtables: {len(vtables)}[/green]")

        for c in classes[:20]:
            console.print(f"  {c.get('name', '?')} @ {c.get('addr', '?')}")

        self.export.save("rtti_classes.json", classes)
        self.export.save("vtables.json", vtables)

    def cmd_flirt(self):
        from core.flirt_matcher import FLIRTMatcher

        console.print("[bold magenta][*] Applying FLIRT signatures...[/bold magenta]")
        matcher = FLIRTMatcher()
        total = matcher.load_all()
        console.print(f"[green][+] Loaded {total} signatures[/green]")

        if total == 0:
            console.print("[yellow][!] No signatures in signatures/ folder[/yellow]")
            console.print("[yellow][!] Place .pat files there[/yellow]")
            return

        all_matches = []
        for region in self.scanner.list_regions()[:20]:
            matches = matcher.scan_region(self.scanner, region, max_matches=50)
            all_matches.extend(matches)

        console.print(f"[green][+] Matched {len(all_matches)} functions[/green]")
        self.export.save("flirt_matches.json", all_matches)

    def cmd_bindiff_status(self):
        from core.bindiff_bridge import BinDiffBridge
        bridge = BinDiffBridge()
        status = bridge.status()
        console.print(f"[cyan]BinDiff: {status}[/cyan]")

    def cmd_bind_all(self):
        from core.function_binder import FunctionBinder

        binder = FunctionBinder(self.scanner)

        if self.symbols:
            binder.bind_from_exports(self.symbols)

        import json as _json
        for f in (DXG_ROOT / "dumps").glob("*/flirt_matches.json"):
            try:
                matches = _json.loads(f.read_text())
                binder.bind_from_flirt(matches)
            except Exception:
                pass
            break

        stats = binder.stats()
        console.print(f"[green][+] Bindings: {stats}[/green]")

        path = binder.export("function_bindings.json")
        console.print(f"[green][+] Saved: {path}[/green]")

    def cmd_obfuscation(self):
        from core.obfuscation_engine import ObfuscationEngine

        engine = ObfuscationEngine(self.dis)

        for region in self.scanner.list_regions()[:20]:
            data = self.scanner.read(region["start"], min(region["size"], 1024*1024))
            if len(data) < 256:
                continue
            engine.detect_control_flow_flattening(data)
            engine.detect_string_encryption(data)
            engine.detect_vm_protection(data)

        report = engine.report()
        console.print(f"[green][+] Detections: {report['count']}[/green]")
        for d in report["detections"][:10]:
            console.print(f"  [{d.get('severity', '?')}] {d.get('type', '?')}")

        self.export.save("obfuscation_report.json", report)

    # Attach methods to DXG class
    DXG.cmd_hunt_main = cmd_hunt_main
    DXG.cmd_rtti = cmd_rtti
    DXG.cmd_flirt = cmd_flirt
    DXG.cmd_bindiff_status = cmd_bindiff_status
    DXG.cmd_bind_all = cmd_bind_all
    DXG.cmd_obfuscation = cmd_obfuscation

    return DXG
