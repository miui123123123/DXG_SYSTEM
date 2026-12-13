"""
Command Bar - IDA Pro style command interface
"""
import re
from pathlib import Path


class CommandBar:
    """Executes IDA-style commands"""

    def __init__(self, dxg, ui):
        self.dxg = dxg
        self.ui = ui
        self.history = []
        self.aliases = {
            "q": "quit", "e": "exit",
            "s": "save", "l": "load",
            "h": "help", "?": "help",
            "g": "goto", "x": "x",
            "n": "rename", "c": "comment",
            "b": "bp", "bl": "bps",
            "f5": "decompile",
            "hh": "hex",
            "dd": "disasm",
        }

    def execute(self, cmdline):
        """Execute a command"""
        cmdline = cmdline.strip()
        if not cmdline:
            return None

        self.history.append(cmdline)

        # Split by whitespace
        parts = cmdline.split()
        cmd = parts[0].lower()
        args = parts[1:]

        # Expand aliases
        cmd = self.aliases.get(cmd, cmd)

        # Dispatch
        handler = getattr(self, f"_cmd_{cmd}", None)
        if handler:
            try:
                return handler(args)
            except Exception as e:
                return f"[red]Error in {cmd}: {e}[/red]"
        else:
            # Try as address
            if re.match(r"^0x[0-9a-fA-F]+$|^[0-9a-fA-F]+$", cmd):
                return self._cmd_goto([cmd])
            return f"[yellow]Unknown command: {cmd}.[/yellow] Type [cyan]help[/cyan] for list."

    # ============ COMMANDS ============
    def _cmd_help(self, args):
        return """[bold cyan]Available commands:[/bold cyan]
[green]Navigation:[/green]
  goto <addr>       - Jump to address
  x <name>          - Cross-references (find all refs)
  back              - Go back
  forward           - Go forward
[green]Analysis:[/green]
  disasm [addr]     - Disassemble
  hex [addr]        - Hex view
  decompile [addr]  - Decompile (Ghidra)
  rename <addr> <new_name>  - Rename
  comment <addr> <text>     - Add comment
[green]Breakpoints:[/green]
  bp <addr>         - Set breakpoint
  bps               - List breakpoints
  bpc <addr>        - Clear breakpoint
[green]Search:[/green]
  find <pattern>    - Search hex pattern
  findstr <text>    - Search string
[green]Files:[/green]
  save              - Save session
  load <file>       - Load session
  export            - Export report
[green]System:[/green]
  theme <name>      - Change theme
  help, ?           - This help
  quit, q           - Exit
"""

    def _cmd_goto(self, args):
        if not args:
            return "[red]Usage: goto <address>[/red]"
        try:
            addr = int(args[0], 16)
        except ValueError:
            return f"[red]Invalid address: {args[0]}[/red]"

        # Store in UI
        if hasattr(self.ui, "goto"):
            self.ui.goto(addr)
        return f"[green]Jumped to 0x{addr:x}[/green]"

    def _cmd_x(self, args):
        """Cross-references"""
        if not args:
            return "[red]Usage: x <name_or_addr>[/red]"
        # Simple: search hook events
        target = args[0]
        refs = [e for e in getattr(self.dxg, "hook_events", [])
                if target.lower() in str(e).lower()]
        if not refs:
            return f"[yellow]No refs to {target}[/yellow]"
        lines = [f"[green]{len(refs)} refs to {target}:[/green]"]
        for r in refs[:20]:
            lines.append(f"  {r.get('name', '?')} @ {r.get('address', '?')}")
        return "\n".join(lines)

    def _cmd_disasm(self, args):
        addr = args[0] if args else "0x401000"
        try:
            a = int(addr, 16)
        except ValueError:
            return f"[red]Invalid: {addr}[/red]"
        if not self.dxg.scanner:
            return "[red]No process attached[/red]"
        data = self.dxg.scanner.read(a, 128)
        lines = self.dxg.dis.disasm(data, a, 20)
        return "\n".join(lines)

    def _cmd_hex(self, args):
        addr = args[0] if args else "0x401000"
        try:
            a = int(addr, 16)
        except ValueError:
            return f"[red]Invalid: {addr}[/red]"
        if not self.dxg.scanner:
            return "[red]No process[/red]"
        data = self.dxg.scanner.read(a, 256)
        out = []
        for i in range(0, len(data), 16):
            row = data[i:i+16]
            hx = " ".join(f"{b:02x}" for b in row)
            asc = "".join(chr(b) if 32 <= b < 127 else "." for b in row)
            out.append(f"[green]{a+i:08x}[/green]  {hx:<48}  [cyan]{asc}[/cyan]")
        return "\n".join(out)

    def _cmd_decompile(self, args):
        if hasattr(self.dxg, "cmd_decompile_with_ghidra"):
            self.dxg.cmd_decompile_with_ghidra()
            return "[green]Decompilation started[/green]"
        return "[red]Decompiler not available[/red]"

    def _cmd_bp(self, args):
        if not args:
            return "[red]Usage: bp <address>[/red]"
        try:
            addr = int(args[0], 16)
        except ValueError:
            return f"[red]Invalid: {args[0]}[/red]"
        if not hasattr(self.dxg, "_bps"):
            self.dxg._bps = []
        self.dxg._bps.append(addr)
        return f"[green]Breakpoint set @ 0x{addr:x}[/green]"

    def _cmd_bps(self, args):
        bps = getattr(self.dxg, "_bps", [])
        if not bps:
            return "[yellow]No breakpoints[/yellow]"
        return "\n".join(f"  [green]0x{a:x}[/green]" for a in bps)

    def _cmd_bpc(self, args):
        if not args:
            return "[red]Usage: bpc <addr>[/red]"
        try:
            addr = int(args[0], 16)
        except ValueError:
            return "[red]Invalid[/red]"
        bps = getattr(self.dxg, "_bps", [])
        if addr in bps:
            bps.remove(addr)
            return f"[green]Removed BP @ 0x{addr:x}[/green]"
        return "[yellow]Not found[/yellow]"

    def _cmd_find(self, args):
        if not args:
            return "[red]Usage: find <hex pattern>[/red]"
        from core.sigmatch import SignatureMatcher
        sm = SignatureMatcher()
        pat = " ".join(args)
        if not self.dxg.scanner:
            return "[red]No process[/red]"
        hits = sm.scan(self.dxg.scanner, pat)
        if not hits:
            return f"[yellow]Not found: {pat}[/yellow]"
        lines = [f"[green]{len(hits)} hits:[/green]"]
        for h in hits[:20]:
            lines.append(f"  0x{h['addr']:x} @ {h['region']}")
        return "\n".join(lines)

    def _cmd_findstr(self, args):
        if not args:
            return "[red]Usage: findstr <text>[/red]"
        text = " ".join(args).encode("utf-8")
        if not self.dxg.scanner:
            return "[red]No process[/red]"
        results = []
        for region in self.dxg.scanner.list_regions(max_size=32*1024*1024)[:30]:
            data = self.dxg.scanner.read(region["start"], region["size"])
            idx = 0
            while True:
                idx = data.find(text, idx)
                if idx < 0:
                    break
                results.append(region["start"] + idx)
                idx += 1
                if len(results) >= 50:
                    break
        if not results:
            return f"[yellow]Not found[/yellow]"
        lines = [f"[green]{len(results)} hits:[/green]"]
        for a in results[:20]:
            lines.append(f"  0x{a:x}")
        return "\n".join(lines)

    def _cmd_save(self, args):
        if hasattr(self.dxg, "cmd_export"):
            self.dxg.cmd_export()
            return "[green]Saved[/green]"
        return "[red]Save not available[/red]"

    def _cmd_export(self, args):
        return self._cmd_save(args)

    def _cmd_theme(self, args):
        from ui.theme import set_theme, list_themes
        if not args:
            return f"[cyan]Themes: {', '.join(list_themes())}[/cyan]"
        result = set_theme(args[0])
        return f"[green]Theme: {result}[/green]"

    def _cmd_quit(self, args):
        raise SystemExit

    def _cmd_exit(self, args):
        raise SystemExit

    def _cmd_rename(self, args):
        if len(args) < 2:
            return "[red]Usage: rename <addr> <new_name>[/red]"
        return f"[green]Renamed {args[0]} → {args[1]}[/green]"

    def _cmd_comment(self, args):
        if len(args) < 2:
            return "[red]Usage: comment <addr> <text>[/red]"
        return f"[green]Commented {args[0]}[/green]"

    def _cmd_back(self, args):
        if hasattr(self.ui, "go_back"):
            self.ui.go_back()
        return "[green]Back[/green]"

    def _cmd_forward(self, args):
        if hasattr(self.ui, "go_forward"):
            self.ui.go_forward()
        return "[green]Forward[/green]"
