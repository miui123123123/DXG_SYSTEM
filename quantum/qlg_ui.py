"""
QLG UI - The Quantum interface
"""
import os
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from ui.theme import style
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.prompt import Prompt
from rich.columns import Columns


console = Console()


class QLGUI:
    def __init__(self, dxg_instance):
        self.dxg = dxg_instance
        self._init_engines()

    def _init_engines(self):
        from quantum.quantum_state import QuantumState
        from quantum.event_collector import EventCollector
        from quantum.relation_engine import RelationEngine
        from quantum.ml_predictor import MLPredictor
        from quantum.behavior_model import BehaviorModel
        from quantum.semantic_tagger import SemanticTagger
        from quantum.heatmap import Heatmap
        from quantum.graph_builder import LiveGraphBuilder
        from quantum.auto_reasoner import AutoReasoner

        self.state = QuantumState()
        self.collector = EventCollector(self.state)
        self.relations = RelationEngine(self.state)
        self.predictor = MLPredictor(self.state)
        self.behavior = BehaviorModel(self.state)
        self.tagger = SemanticTagger(self.state)
        self.heatmap = Heatmap(self.state)
        self.graph = LiveGraphBuilder(self.state)
        self.reasoner = AutoReasoner(
            self.state, self.relations, self.predictor, self.tagger
        )

    def sync_from_dxg(self):
        """Pull events from DXG into quantum state"""
        events = getattr(self.dxg, "hook_events", [])
        for e in events[-500:]:
            self.collector.push(e)
        # Also from clicks
        for c in getattr(self.dxg, "click_log", [])[-200:]:
            self.collector.push(c)

    def dashboard(self):
        """The quantum dashboard"""
        while True:
            os.system("cls" if sys.platform == "win32" else "clear")

            # Sync data
            self.sync_from_dxg()

            # Update models
            self.behavior.infer()
            self.relations.analyze_all()
            preds = self.predictor.predict_all(top_n=20)
            self.reasoner.generate()

            # Header
            console.print(Panel.fit(
                f"[bold bright_cyan]⚛️  QUANTUM LEARNING GRAPH[/bold bright_cyan]\n"
                f"[dim]The Live Brain of DXG · v9.0[/dim]",
                border_style="bright_cyan"
            ))

            # Snapshot
            snap = self.state.snapshot()
            snap_table = Table(box=None, show_header=False, padding=(0, 1))
            snap_table.add_column("k", style="dim", width=20)
            snap_table.add_column("v", style="bright_cyan")
            snap_table.add_row("Uptime", f"{snap['uptime']:.0f}s")
            snap_table.add_row("Behavior", f"[bright_yellow]{snap['flow_state']}[/]")
            snap_table.add_row("Functions", f"{snap['functions_total']:,}")
            snap_table.add_row("Total Calls", f"{snap['total_calls']:,}")
            snap_table.add_row("Hot Addresses", f"{snap['hot_addresses']:,}")
            snap_table.add_row("Clicks", f"{snap['clicks']:,}")
            snap_table.add_row("API Calls", f"{snap['api_calls']:,}")
            snap_table.add_row("Predictions", f"{snap['predictions']:,}")

            console.print(Panel(snap_table, title="📊 Snapshot",
                                border_style=style("border")))

            # Heatmap
            console.print(self.heatmap.render(top_n=15))

            # Suggestions
            sugg = self.reasoner.top_suggestions(5)
            if sugg:
                st = Table(title="🎯 AI Suggestions", box=None)
                st.add_column("Priority", style="yellow", width=8)
                st.add_column("Action", style="white")
                st.add_column("Reason", style="dim")
                for s in sugg:
                    priority_color = {"high": "red", "medium": "yellow", "low": "cyan"}.get(
                        s.get("priority", "low"), "white")
                    st.add_row(
                        f"[{priority_color}]{s.get('priority', '?')}[/]",
                        s.get("action", "?")[:50],
                        s.get("reason", "")[:60],
                    )
                console.print(st)

            console.print("\n[dim]Commands: [r]efresh · [a]nalyze · [g]raph · [s]ave · [b]ack[/dim]")
            cmd = Prompt.ask("[bright_cyan]qLG>[/bright_cyan]", default="r").strip().lower()

            if cmd == "b":
                break
            elif cmd == "a":
                self.analyze_deep()
            elif cmd == "g":
                self.graph_view()
            elif cmd == "s":
                self.save()

    def analyze_deep(self):
        """Deep analysis"""
        os.system("cls" if sys.platform == "win32" else "clear")
        console.print(Panel.fit("[bold]DEEP ANALYSIS[/bold]", border_style="bright_cyan"))

        self.sync_from_dxg()
        self.relations.analyze_all()
        preds = self.predictor.predict_all(top_n=50)
        self.tagger.tag_all([
            {"name": k, "size": 0} for k in self.state.functions_called.keys()
        ], call_counts=dict(self.state.functions_called))

        # Show predictions
        console.print("\n[bold bright_yellow]🧠 ML Predictions[/bold bright_yellow]")
        t = Table(box=None)
        t.add_column("Function", style="cyan")
        t.add_column("Calls", style="yellow", justify="right")
        t.add_column("Predicted Role", style="green")
        t.add_column("Confidence", style="magenta")
        for p in preds[:20]:
            t.add_row(
                p["function"][:40],
                str(p["call_count"]),
                p["prediction"]["role"][:25],
                f"{p['prediction']['confidence']:.2f}",
            )
        console.print(t)

        # Relations
        rel = self.relations.report()
        console.print(f"\n[bold bright_yellow]🔗 Top Relations[/bold bright_yellow]")
        rt = Table(box=None)
        rt.add_column("From", style="cyan")
        rt.add_column("To", style="green")
        rt.add_column("Strength", style="yellow")
        for r in rel["top_relations"][:15]:
            rt.add_row(r["from"][:30], r["to"][:30], f"{r['strength']:.1f}")
        console.print(rt)

        # Semantic tags
        tag_rep = self.tagger.report()
        console.print(f"\n[bold bright_yellow]🏷️  Tags[/bold bright_yellow]")
        for tag, count in list(tag_rep["tag_distribution"].items())[:15]:
            console.print(f"  {tag:20} {count}")

        Prompt.ask("[dim]Enter to continue[/dim]", default="")

    def graph_view(self):
        """Show graph"""
        os.system("cls" if sys.platform == "win32" else "clear")
        console.print(Panel.fit("[bold]LIVE GRAPH[/bold]", border_style="bright_cyan"))

        self.sync_from_dxg()
        report = self.graph.rebuild()

        console.print(f"Nodes: {report['nodes']}  Edges: {report['edges']}")

        # Save
        from utils.paths import DXG_ROOT
        out_dir = DXG_ROOT / "reports"
        out_dir.mkdir(parents=True, exist_ok=True)
        self.graph.to_dot(out_dir / "quantum_graph.dot")
        self.graph.to_mermaid(out_dir / "quantum_graph.md")
        self.graph.to_json(out_dir / "quantum_graph.json")
        console.print(f"[green]✓ Saved to {out_dir}[/green]")

        # Top edges
        t = Table(title="Top Relations")
        t.add_column("From", style="cyan")
        t.add_column("To", style="green")
        t.add_column("Weight", style="yellow")
        for (a, b), w in report["top_edges"][:20]:
            t.add_row(a[:40], b[:40], str(w))
        console.print(t)

        Prompt.ask("[dim]Enter to continue[/dim]", default="")

    def save(self):
        """Save all quantum state"""
        from utils.paths import DXG_ROOT
        out_dir = DXG_ROOT / "reports"
        out_dir.mkdir(parents=True, exist_ok=True)

        self.sync_from_dxg()
        self.state.save("quantum_state.json")

        import json
        (out_dir / "quantum_relations.json").write_text(
            json.dumps(self.relations.report(), indent=2, default=str),
            encoding="utf-8"
        )
        (out_dir / "quantum_predictions.json").write_text(
            json.dumps(self.predictor.report(), indent=2, default=str),
            encoding="utf-8"
        )
        (out_dir / "quantum_behavior.json").write_text(
            json.dumps(self.behavior.report(), indent=2, default=str),
            encoding="utf-8"
        )
        (out_dir / "quantum_suggestions.json").write_text(
            json.dumps(self.reasoner.report(), indent=2, default=str),
            encoding="utf-8"
        )

        console.print(f"[green]✓ All quantum data saved to {out_dir}[/green]")
        time.sleep(1)

    def live_mode(self):
        """Live mode - auto-updating dashboard"""
        try:
            from rich.live import Live
            from rich.layout import Layout

            with Live(self._render_live(), refresh_per_second=2, screen=True) as live:
                while True:
                    time.sleep(0.5)
                    self.sync_from_dxg()
                    self.behavior.infer()
                    live.update(self._render_live())
        except KeyboardInterrupt:
            pass

    def _render_live(self):
        """Single frame for live mode"""
        from rich.console import Group
        self.relations.analyze_all()
        snap = self.state.snapshot()

        parts = [
            Panel.fit(f"[bold bright_cyan]⚛️  QLG LIVE[/bold bright_cyan] "
                      f"· Uptime {snap['uptime']:.0f}s · State: {snap['flow_state']}"),
            self.heatmap.render(top_n=10),
        ]

        sugg = self.reasoner.top_suggestions(3)
        if sugg:
            st = Table(box=None)
            st.add_column("Priority", style="yellow")
            st.add_column("Action", style="white")
            for s in sugg:
                st.add_row(s.get("priority", "?"), s.get("action", "?")[:60])
            parts.append(Panel(st, title="🎯 Suggestions"))

        return Group(*parts)
