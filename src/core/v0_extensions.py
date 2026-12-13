"""
V0 Extensions - Base DXG methods
These are the core methods that every DXG instance needs.
They provide fallbacks for commands that would otherwise be defined in greaper.py.
"""

def extend_dxg_v0(DXG, console, Prompt, DXG_ROOT):
    """Add base methods if they don't exist"""

    # ============================================
    # AI Memory Scan
    # ============================================
    if not hasattr(DXG, "cmd_scan"):
        def cmd_scan(self):
            """AI Memory Scan"""
            if not getattr(self, "scanner", None):
                console.print("[red]No process attached[/red]")
                return
            try:
                from core.ai_engine import AIEngine
                ai = AIEngine()
                results = ai.analyze(self.scanner, max_regions=100)
                self.ai_patterns = results
                console.print(f"[green]✓ {len(results)} regions analyzed[/green]")
            except Exception as e:
                console.print(f"[red]Scan error: {e}[/red]")
        DXG.cmd_scan = cmd_scan

    # ============================================
    # Signature Scan
    # ============================================
    if not hasattr(DXG, "cmd_sig"):
        def cmd_sig(self):
            """AOB Signature Scan"""
            if not getattr(self, "scanner", None):
                console.print("[red]No process[/red]")
                return
            try:
                pat = Prompt.ask("[cyan]AOB pattern[/cyan]") if Prompt else ""
                if not pat:
                    console.print("[yellow]No pattern[/yellow]")
                    return
                from core.sigmatch import SignatureMatcher
                sm = SignatureMatcher()
                hits = sm.scan(self.scanner, pat)
                console.print(f"[green]✓ {len(hits)} hits[/green]")
            except Exception as e:
                console.print(f"[red]Sig error: {e}[/red]")
        DXG.cmd_sig = cmd_sig

    # ============================================
    # Export
    # ============================================
    if not hasattr(DXG, "cmd_export"):
        def cmd_export(self):
            """Export session"""
            try:
                if hasattr(self, "export") and self.export:
                    meta = {
                        "game": getattr(self, "proc_name", "?"),
                        "pid": getattr(self, "pid", None),
                        "symbols": getattr(self, "symbols", []),
                        "hooks": getattr(self, "hook_events", []),
                    }
                    self.export.finalize(meta)
                console.print("[green]✓ Exported[/green]")
            except Exception as e:
                console.print(f"[red]Export error: {e}[/red]")
        DXG.cmd_export = cmd_export

    # ============================================
    # Frida: ensure helper
    # ============================================
    if not hasattr(DXG, "_ensure_frida"):
        def _ensure_frida(self):
            if not hasattr(self, "frida") or not self.frida:
                console.print("[red]Frida not initialized[/red]")
                return False
            if not getattr(self.frida, "session", None):
                try:
                    if not getattr(self, "pid", None):
                        console.print("[red]No PID to attach[/red]")
                        return False
                    self.frida.attach(self.pid)
                except Exception as e:
                    console.print(f"[red]Frida attach failed: {e}[/red]")
                    return False
            return True
        DXG._ensure_frida = _ensure_frida

    # ============================================
    # Frida Hooks
    # ============================================
    if not hasattr(DXG, "cmd_frida_hook"):
        def cmd_frida_hook(self):
            """Source Extractor hook"""
            if not self._ensure_frida():
                return
            module = ""
            if Prompt:
                module = Prompt.ask("[cyan]Module[/cyan]",
                                    default=getattr(self, "proc_name", ""))
            try:
                self.frida.load_hook("source_extractor.js",
                                     {"MODULE": module, "ADDRESS": ""})
                console.print("[green]✓ Hook active[/green]")
            except Exception as e:
                console.print(f"[red]{e}[/red]")
        DXG.cmd_frida_hook = cmd_frida_hook

    if not hasattr(DXG, "cmd_api_trace"):
        def cmd_api_trace(self):
            """API Tracer"""
            if not self._ensure_frida():
                return
            try:
                self.frida.load_hook("api_tracer.js")
                console.print("[green]✓ API tracer active[/green]")
            except Exception as e:
                console.print(f"[red]{e}[/red]")
        DXG.cmd_api_trace = cmd_api_trace

    if not hasattr(DXG, "cmd_click_log"):
        def cmd_click_log(self):
            """Click Logger"""
            if not self._ensure_frida():
                return
            try:
                self.frida.load_hook("click_logger.js")
                console.print("[green]✓ Click logger active[/green]")
            except Exception as e:
                console.print(f"[red]{e}[/red]")
        DXG.cmd_click_log = cmd_click_log

    if not hasattr(DXG, "cmd_crypto_hook"):
        def cmd_crypto_hook(self):
            """Crypto Hook"""
            if not self._ensure_frida():
                return
            try:
                self.frida.load_hook("crypto_hook.js")
                console.print("[green]✓ Crypto hook active[/green]")
            except Exception as e:
                console.print(f"[red]{e}[/red]")
        DXG.cmd_crypto_hook = cmd_crypto_hook

    if not hasattr(DXG, "cmd_network_hook"):
        def cmd_network_hook(self):
            """Network Hook"""
            if not self._ensure_frida():
                return
            try:
                self.frida.load_hook("network_hook.js")
                console.print("[green]✓ Network hook active[/green]")
            except Exception as e:
                console.print(f"[red]{e}[/red]")
        DXG.cmd_network_hook = cmd_network_hook

    if not hasattr(DXG, "cmd_anti_debug_bypass"):
        def cmd_anti_debug_bypass(self):
            """Anti-Debug Bypass"""
            if not self._ensure_frida():
                return
            try:
                self.frida.load_hook("anti_debug_bypass.js")
                console.print("[green]✓ Anti-debug bypass active[/green]")
            except Exception as e:
                console.print(f"[red]{e}[/red]")
        DXG.cmd_anti_debug_bypass = cmd_anti_debug_bypass

    # ============================================
    # Pick/Attach (fallback)
    # ============================================
    if not hasattr(DXG, "cmd_pick"):
        def cmd_pick(self):
            """Pick process (fallback)"""
            console.print("[yellow]Pick process not implemented in this context[/yellow]")
        DXG.cmd_pick = cmd_pick

    return DXG
