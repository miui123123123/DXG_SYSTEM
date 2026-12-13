"""
V16 Extensions - Ghidra Methods in DXG
"""

def extend_dxg_v16(DXG, console, Prompt, DXG_ROOT):
    """Add v16 features - Ghidra techniques reimplemented in Python"""

    # ============ FUNCTION ID ============
    def cmd_fid_matcher(self):
        from ghidra_methods.fid_matcher import FunctionID

        fid = FunctionID()
        console.print("[bold cyan]═══ FUNCTION ID MATCHER ═══[/bold cyan]")
        console.print("[dim]Ghidra's FunctionID technique in Python[/dim]")
        console.print("")

        if not self.scanner:
            console.print("[red]No process attached[/red]")
            return

        addr = Prompt.ask("[cyan]Function address (hex)[/cyan]")
        try:
            a = int(addr, 16)
        except ValueError:
            console.print("[red]Invalid[/red]")
            return

        code = self.scanner.read(a, 512)
        if not code:
            console.print("[red]Cannot read memory[/red]")
            return

        features = fid.extract_features(code, a)
        hash_val = fid.hash_function(code, a)

        console.print(f"[green]Function hash: {hash_val}[/green]")
        console.print(f"[cyan]Size: {features['size']} bytes[/cyan]")
        console.print(f"[cyan]Opcodes: {len(features['opcode_sequence'])}[/cyan]")
        console.print(f"[cyan]Constants: {len(features['constants'])}[/cyan]")

        match = fid.lookup(code, a)
        if match:
            console.print(f"[green]Match: {match}[/green]")
        else:
            console.print("[yellow]No exact match in database[/yellow]")

    # ============ BSIM ============
    def cmd_bsim(self):
        from ghidra_methods.bsim_matcher import BSimMatcher

        bsim = BSimMatcher()
        console.print("[bold cyan]═══ BSim MATCHER ═══[/bold cyan]")
        console.print("[dim]Fuzzy function matching (Ghidra BSim)[/dim]")

        if not self.scanner:
            return

        # Scan a few functions
        console.print("[*] Scanning for similar functions...")
        matches = 0
        for sym in self.symbols[:20]:
            addr = sym.get("addr")
            if addr:
                try:
                    a = int(addr, 16) if isinstance(addr, str) else addr
                    code = self.scanner.read(a, 256)
                    if code:
                        bsim.add_function(sym.get("name", "?"), code)
                        matches += 1
                except Exception:
                    pass

        console.print(f"[green]Indexed {matches} functions[/green]")

        # Match a random one
        if matches >= 2:
            target_name = self.symbols[0].get("name", "?")
            target_addr = self.symbols[0].get("addr")
            if target_addr:
                a = int(target_addr, 16) if isinstance(target_addr, str) else target_addr
                code = self.scanner.read(a, 256)
                results = bsim.match(code, threshold=0.7)
                console.print(f"\n[cyan]Similar to {target_name}:[/cyan]")
                for r in results[:10]:
                    console.print(f"  {r['similarity']:.3f}  {r['name']}")

    # ============ P-CODE ============
    def cmd_pcode_ghidra(self):
        from ghidra_methods.pcode_engine import PCodeEngine

        console.print("[bold cyan]═══ P-CODE ENGINE ═══[/bold cyan]")
        console.print("[dim]Ghidra's intermediate representation[/dim]")

        if not self.scanner:
            return

        addr = Prompt.ask("[cyan]Address (hex)[/cyan]")
        try:
            a = int(addr, 16)
        except ValueError:
            return

        code = self.scanner.read(a, 256)
        asm = self.dis.disasm(code, a, 30)

        engine = PCodeEngine()
        pcode_insts = engine.convert_function(asm)

        console.print(f"\n[green]{len(pcode_insts)} P-Code instructions[/green]\n")
        for line in engine.to_text()[:40]:
            console.print(f"  [cyan]{line}[/cyan]")

    # ============ DEMANGLER ============
    def cmd_demangler(self):
        from ghidra_methods.demangler import Demangler

        console.print("[bold cyan]═══ DEMANGLER ═══[/bold cyan]")
        console.print("[dim]Itanium/MSVC/Rust name demangling[/dim]")

        name = Prompt.ask("[cyan]Mangled name[/cyan]")
        if not name:
            return

        d = Demangler()
        result = d.demangle(name)
        console.print(f"\n[green]Demangled:[/green]")
        console.print(f"  [cyan]{result}[/cyan]")

    # ============ CONST PROPAGATION ============
    def cmd_const_prop(self):
        from ghidra_methods.pcode_engine import PCodeEngine
        from ghidra_methods.const_propagation import ConstPropagator

        console.print("[bold cyan]═══ CONSTANT PROPAGATION ═══[/bold cyan]")

        if not self.scanner:
            return

        addr = Prompt.ask("[cyan]Address[/cyan]")
        try:
            a = int(addr, 16)
        except ValueError:
            return

        code = self.scanner.read(a, 256)
        asm = self.dis.disasm(code, a, 30)

        engine = PCodeEngine()
        pcode = engine.convert_function(asm)

        prop = ConstPropagator()
        optimized = prop.propagate(pcode)

        console.print(f"[cyan]Original: {len(pcode)} instructions[/cyan]")
        console.print(f"[green]Optimized: {len(optimized)} instructions[/green]")
        console.print(f"[cyan]Constants: {prop.stats()['constants_resolved']}[/cyan]")

    # ============ TYPE INFERENCE ============
    def cmd_type_infer(self):
        from ghidra_methods.type_inference import TypeInference

        console.print("[bold cyan]═══ TYPE INFERENCE ═══[/bold cyan]")

        if not self.scanner:
            return

        addr = Prompt.ask("[cyan]Function address[/cyan]")
        try:
            a = int(addr, 16)
        except ValueError:
            return

        code = self.scanner.read(a, 1024)
        asm = self.dis.disasm(code, a, 100)

        ti = TypeInference()
        result = ti.analyze(asm)

        console.print(f"\n[green]Variables:[/green]")
        for var, t in list(result["variables"].items())[:20]:
            console.print(f"  {var}: {t}")

        console.print(f"\n[green]Struct fields:[/green]")
        for base, fields in list(result["struct_fields"].items())[:5]:
            console.print(f"  {base}:")
            for off, t in sorted(fields.items())[:10]:
                console.print(f"    +0x{off:x}: {t}")

    # ============ PROGRAM SLICING ============
    def cmd_slicer(self):
        from ghidra_methods.pcode_engine import PCodeEngine
        from ghidra_methods.slicing_engine import Slicer

        console.print("[bold cyan]═══ PROGRAM SLICER ═══[/bold cyan]")

        if not self.scanner:
            return

        addr = Prompt.ask("[cyan]Address[/cyan]")
        try:
            a = int(addr, 16)
        except ValueError:
            return

        code = self.scanner.read(a, 256)
        asm = self.dis.disasm(code, a, 30)

        engine = PCodeEngine()
        pcode = engine.convert_function(asm)

        slicer = Slicer()
        for inst in pcode:
            slicer.add_instruction(inst)

        target = Prompt.ask("[cyan]Variable to slice[/cyan]", default="rax")
        slice_result = slicer.backward_slice(target)

        console.print(f"\n[green]Backward slice for {target}:[/green]")
        for s in slice_result[:20]:
            console.print(f"  depth={s['depth']} var={s['var']}")

    # ============ SIGNATURE DB ============
    def cmd_sig_db(self):
        from ghidra_methods.signature_db import SignatureDB

        db = SignatureDB()
        console.print("[bold cyan]═══ SIGNATURE DATABASE ═══[/bold cyan]")
        console.print(f"[cyan]Loaded: {db.stats()['entries']} entries[/cyan]")
        console.print(f"[cyan]Dir: {db.db_dir}[/cyan]")

    # Attach
    DXG.cmd_fid_matcher = cmd_fid_matcher
    DXG.cmd_bsim = cmd_bsim
    DXG.cmd_pcode_ghidra = cmd_pcode_ghidra
    DXG.cmd_demangler = cmd_demangler
    DXG.cmd_const_prop = cmd_const_prop
    DXG.cmd_type_infer = cmd_type_infer
    DXG.cmd_slicer = cmd_slicer
    DXG.cmd_sig_db = cmd_sig_db

    return DXG
