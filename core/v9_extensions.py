"""
V9 Extensions - Quantum Learning Graph
"""

def extend_dxg_v9(DXG, console, Prompt, DXG_ROOT):
    """Add v9 features - QLG"""

    def cmd_quantum(self):
        """Open the Quantum Learning Graph UI"""
        try:
            from quantum.qlg_ui import QLGUI
            ui = QLGUI(self)
            ui.dashboard()
        except Exception as e:
            console.print(f"[red]{e}[/red]")
            import traceback
            console.print(traceback.format_exc())

    def cmd_quantum_live(self):
        """Live QLG dashboard"""
        try:
            from quantum.qlg_ui import QLGUI
            ui = QLGUI(self)
            console.print("[cyan]Press Ctrl+C to stop[/cyan]")
            time.sleep(1)
            ui.live_mode()
        except KeyboardInterrupt:
            console.print("[yellow]Stopped[/yellow]")
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    def cmd_quantum_save(self):
        """Save quantum state"""
        try:
            from quantum.qlg_ui import QLGUI
            ui = QLGUI(self)
            ui.save()
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    def cmd_heatmap(self):
        """Show heatmap"""
        try:
            from quantum.qlg_ui import QLGUI
            ui = QLGUI(self)
            ui.sync_from_dxg()
            console.print(ui.heatmap.render(top_n=30))
            console.print(ui.heatmap.render_memory(top_n=30))
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    def cmd_ai_suggestions(self):
        """Show AI suggestions only"""
        try:
            from quantum.qlg_ui import QLGUI
            ui = QLGUI(self)
            ui.sync_from_dxg()
            ui.relations.analyze_all()
            ui.predictor.predict_all(top_n=20)
            ui.reasoner.generate()

            suggestions = ui.reasoner.top_suggestions(20)
            if not suggestions:
                console.print("[yellow]No suggestions yet - play the game more[/yellow]")
                return

            from rich.table import Table
            t = Table(title="🎯 AI Suggestions")
            t.add_column("Priority", style="yellow")
            t.add_column("Action", style="cyan")
            t.add_column("Reason", style="white")
            for s in suggestions:
                t.add_row(
                    s.get("priority", "?"),
                    s.get("action", "?")[:50],
                    s.get("reason", "")[:60],
                )
            console.print(t)
        except Exception as e:
            console.print(f"[red]{e}[/red]")

    import time
    DXG.cmd_quantum = cmd_quantum
    DXG.cmd_quantum_live = cmd_quantum_live
    DXG.cmd_quantum_save = cmd_quantum_save
    DXG.cmd_heatmap = cmd_heatmap
    DXG.cmd_ai_suggestions = cmd_ai_suggestions

    return DXG
