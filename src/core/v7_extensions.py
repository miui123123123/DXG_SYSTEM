"""
V7 Extensions - IDA-Style UI integration
"""

def extend_dxg_v7(DXG, console, Prompt, DXG_ROOT):
    """Add v7 features - mainly the new UI"""

    def cmd_ida_ui(self):
        """Launch IDA-Style UI"""
        try:
            from ui.ida_ui import IDAUI
            ui = IDAUI(self)
            ui.run()
        except Exception as e:
            console.print(f"[red]UI error: {e}[/red]")
            import traceback
            console.print(traceback.format_exc())

    def cmd_dashboard(self):
        """Launch live dashboard"""
        try:
            from ui.dashboard import Dashboard
            d = Dashboard()
            d.start()
            console.print("[green]Dashboard active. Press Ctrl+C to stop[/green]")
            try:
                while True:
                    time.sleep(1)
                    d.update_stats({
                        "game": self.proc_name,
                        "pid": self.pid,
                        "regions": len(self.scanner.list_regions()) if self.scanner else 0,
                        "symbols": len(self.symbols),
                        "hooks": len(self.hook_events),
                        "clicks": len(self.click_log),
                        "recent_events": self.hook_events[-15:],
                    })
                    d.refresh()
            except KeyboardInterrupt:
                d.stop()
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    import time
    DXG.cmd_ida_ui = cmd_ida_ui
    DXG.cmd_dashboard = cmd_dashboard

    return DXG
