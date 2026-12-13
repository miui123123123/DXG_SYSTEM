"""
Extensions to main DXG class - plug these into greaper.py
"""

def extend_dxg(DXG):
    """Add new commands to DXG class"""

    def cmd_hunt_main(self):
        """Hunt for main() and reconstruct source"""
        from core.main_hunter import MainHunter
        from core.source_reconstructor import SourceReconstructor

        console.print("[bold magenta][*] Hunting for main()...[/bold magenta]")
        hunter = MainHunter(self.scanner, self.proc_name, self.proc_exe)

        # Detect platform
        if self.proc_exe and self.proc_exe.endswith(".exe"):
            results = hunter.hunt_pe_main()
        else:
            results = hunter.hunt_elf_main()

        for r in results[:20]:
            console.print(f"  {r}")

        # Extract rodata strings
        strings = hunter.extract_rodata_strings()
        console.print(f"[green][+] Found {len(strings)} strings[/green]")

        # Read main
        if hunter.main_addr:
            main_bytes = hunter.read_main()
            console.print(f"[green][+] Main @ 0x{hunter.main_addr:x} ({len(main_bytes)} bytes)[/green]")

            # Reconstruct
            recon = SourceReconstructor(self.dis)
            pseudo = recon.reconstruct_with_types(main_bytes, hunter.main_addr, "main")
            path = recon.save_source(pseudo, f"main_{hunter.main_addr:x}.c")
            console.print(f"[green][+] Source saved: {path}[/green]")

        self.export.save("main_hunt.json", hunter.report())

    def cmd_rtti(self):
        """Extract RTTI classes & vtables"""
        from core.rtti_decoder import RTTIDecoder

        console.print("[bold magenta][*] Decoding RTTI...[/bold magenta]")
        is_pe = self.proc_exe and self.proc_exe.endswith(".exe")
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
        """Apply FLIRT signatures"""
        from core.flirt_matcher import FLIRTMatcher

        console.print("[bold magenta][*] Applying FLIRT signatures...[/bold magenta]")
        matcher = FLIRTMatcher()
        total = matcher.load_all()
        console.print(f"[green][+] Loaded {total} signatures[/green]")

        if total == 0:
            console.print("[yellow][!] No signatures found in signatures/[/yellow]")
            console.print("[yellow][!] Place .pat files in DXG/signatures/[/yellow]")
            return

        # Scan all regions
        all_matches = []
        for region in self.scanner.list_regions()[:20]:
            matches = matcher.scan_region(self.scanner, region, max_matches=50)
            all_matches.extend(matches)

        console.print(f"[green][+] Matched {len(all_matches)} functions[/green]")
        self.export.save("flirt_matches.json", all_matches)

    def cmd_bindiff_status(self):
        """Check BinDiff availability"""
        from core.bindiff_bridge import BinDiffBridge
        bridge = BinDiffBridge()
        status = bridge.status()
        console.print(f"[cyan]BinDiff: {status}[/cyan]")

    def cmd_bind_all(self):
        """Bind all discovered names to addresses"""
        from core.function_binder import FunctionBinder

        binder = FunctionBinder(self.scanner)

        # From symbols
        if self.symbols:
            binder.bind_from_exports(self.symbols)

        # From FLIRT
        flirt_file = None
        for f in (DXG_ROOT / "dumps").glob("*/flirt_matches.json"):
            flirt_file = f
            break
        if flirt_file:
            import json
            matches = json.loads(flirt_file.read_text())
            binder.bind_from_flirt(matches)

        stats = binder.stats()
        console.print(f"[green][+] Bindings: {stats}[/green]")

        path = binder.export("function_bindings.json")
        console.print(f"[green][+] Saved: {path}[/green]")

    def cmd_obfuscation(self):
        """Detect obfuscation"""
        from core.obfuscation_engine import ObfuscationEngine

        engine = ObfuscationEngine(self.dis)

        # Scan code regions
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

    # Attach to class
    DXG.cmd_hunt_main = cmd_hunt_main
    DXG.cmd_rtti = cmd_rtti
    DXG.cmd_flirt = cmd_flirt
    DXG.cmd_bindiff_status = cmd_bindiff_status
    DXG.cmd_bind_all = cmd_bind_all
    DXG.cmd_obfuscation = cmd_obfuscation

    return DXG
