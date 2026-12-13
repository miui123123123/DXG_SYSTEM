"""
V19 Extensions - Deep Understanding Engine
"""

def extend_dxg_v19(DXG, console, Prompt, DXG_ROOT):
    """Add v19 features - Deep Understanding"""

    # ============ BEHAVIOR TRACER ============
    def cmd_behavior_trace(self):
        from deep_understanding.behavior_tracer import BehaviorTracer

        console.print("[bold cyan]═══ BEHAVIOR TRACER ═══[/bold cyan]")
        console.print("[dim]Tracks what functions DO during gameplay[/dim]\n")

        if not self.hook_events:
            console.print("[yellow]No hook events yet. Start hooks first:[/yellow]")
            console.print("  • [5] Source Extractor")
            console.print("  • [6] API Tracer")
            return

        tracer = BehaviorTracer()

        console.print(f"[cyan]Processing {len(self.hook_events)} events...[/cyan]")

        for evt in self.hook_events:
            if evt.get("type") == "call":
                tracer.record_call(
                    evt.get("name", "?"),
                    evt.get("address", 0),
                    evt.get("args", []),
                    evt.get("caller"),
                )
            elif evt.get("type") == "ret":
                tracer.record_return(
                    evt.get("name", "?"),
                    evt.get("address", 0),
                    evt.get("retval"),
                )
            elif evt.get("type") == "api":
                tracer.record_api_call(
                    evt.get("caller", "?"),
                    0,
                    f"{evt.get('dll')}!{evt.get('fn')}",
                )

        report = tracer.report()

        console.print(f"\n[green]Functions traced: {report['total_functions_traced']}[/green]")
        console.print(f"[green]Total calls: {report['total_calls']}[/green]\n")

        # Top hot functions
        hot = tracer.top_hot_functions(10)
        if hot:
            from rich.table import Table
            t = Table(title="🔥 Hot Functions")
            t.add_column("#", style="dim", width=3)
            t.add_column("Function", style="cyan")
            t.add_column("Calls", style="yellow", justify="right")
            t.add_column("Meaning", style="green")
            for i, (key, count) in enumerate(hot, 1):
                meaning = tracer.get_meaning(key)
                t.add_row(str(i), key[:40], str(count),
                          meaning["suggested_name"][:30])
            console.print(t)

        # Save
        path = DXG_ROOT / "reports" / "behavior_trace.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        import json
        path.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
        console.print(f"\n[green]Saved: {path}[/green]")

    # ============ API CORRELATOR ============
    def cmd_api_correlate(self):
        from deep_understanding.api_correlator import APICorrelator

        console.print("[bold cyan]═══ API CORRELATOR ═══[/bold cyan]")
        console.print("[dim]Correlates API calls to function meanings[/dim]\n")

        if not self.hook_events:
            console.print("[yellow]No events. Start hooks first.[/yellow]")
            return

        correlator = APICorrelator()

        for evt in self.hook_events:
            if evt.get("type") == "api":
                key = evt.get("caller", "unknown")
                api = f"{evt.get('dll')}!{evt.get('fn')}"
                correlator.add_call(key, api)

        if not correlator.function_apis:
            console.print("[yellow]No API calls captured[/yellow]")
            return

        report = correlator.report()

        from rich.table import Table
        t = Table(title="🔗 API Correlations")
        t.add_column("Function", style="cyan")
        t.add_column("Role", style="green")
        t.add_column("Confidence", style="yellow")
        t.add_column("Suggested Name", style="magenta")

        for f in report["functions"][:30]:
            conf = f.get("confidence", 0)
            conf_color = "green" if conf >= 0.7 else ("yellow" if conf >= 0.4 else "red")
            t.add_row(
                f["key"][:30],
                f.get("role", "?")[:20],
                f"[{conf_color}]{conf:.2f}[/{conf_color}]",
                f.get("suggested_name", "?")[:25],
            )
        console.print(t)

    # ============ MEANING EXTRACTOR ============
    def cmd_extract_meaning(self):
        from deep_understanding.behavior_tracer import BehaviorTracer
        from deep_understanding.api_correlator import APICorrelator
        from deep_understanding.meaning_extractor import MeaningExtractor

        console.print("[bold cyan]═══ MEANING EXTRACTOR ═══[/bold cyan]")
        console.print("[dim]Extracts complete meaning from all sources[/dim]\n")

        # Gather from all sources
        tracer = BehaviorTracer()
        correlator = APICorrelator()

        for evt in self.hook_events:
            if evt.get("type") == "call":
                tracer.record_call(evt.get("name", "?"),
                                    evt.get("address", 0))
            elif evt.get("type") == "api":
                key = evt.get("caller", "?")
                api = f"{evt.get('dll')}!{evt.get('fn')}"
                correlator.add_call(key, api)

        extractor = MeaningExtractor()
        meanings = extractor.extract(
            tracer.report() if tracer.functions else None,
            correlator.report() if correlator.function_apis else None,
        )

        if not meanings:
            console.print("[yellow]No data to extract meaning from[/yellow]")
            return

        from rich.table import Table
        t = Table(title="🎯 Function Meanings")
        t.add_column("#", style="dim", width=3)
        t.add_column("Key", style="cyan")
        t.add_column("Suggested Name", style="green")
        t.add_column("Signals", style="yellow")
        t.add_column("Calls", style="dim", justify="right")

        for i, m in enumerate(meanings[:40], 1):
            signals = ", ".join(m.get("signals", [])[:3])
            t.add_row(
                str(i),
                m["key"][:25],
                m["suggested_name"][:25],
                signals[:30],
                str(m.get("call_count", 0)),
            )
        console.print(t)

        # Save
        import json
        path = DXG_ROOT / "reports" / "meanings.json"
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps({
            "meanings": meanings,
        }, indent=2, default=str), encoding="utf-8")
        console.print(f"\n[green]Saved: {path}[/green]")

    # ============ LIVE SEMANTIC ============
    def cmd_live_semantic(self):
        from deep_understanding.live_semantic import LiveSemantic

        console.print("[bold cyan]═══ LIVE SEMANTIC ═══[/bold cyan]")
        console.print("[dim]Builds semantic map from live events[/dim]\n")

        sem = LiveSemantic()
        for evt in self.hook_events:
            sem.process_event(evt)

        report = sem.report()

        console.print(f"[cyan]State: [green]{report['current_state']}[/green][/cyan]")
        console.print(f"[cyan]Events: {report['total_events']}[/cyan]")
        console.print(f"[cyan]Behaviors: {report['total_behaviors']}[/cyan]\n")

        # Timeline preview
        console.print("[yellow]Recent timeline:[/yellow]")
        for evt in sem.timeline[-15:]:
            ts = evt.get("ts", 0)
            kind = evt.get("event", "?")
            target = evt.get("target") or evt.get("key") or evt.get("fn") or "?"
            console.print(f"  [dim]{ts:.1f}s[/dim] {kind:8} → {target}")

    # ============ TRACE ANALYZER ============
    def cmd_trace_analysis(self):
        from deep_understanding.trace_analyzer import TraceAnalyzer

        console.print("[bold cyan]═══ TRACE ANALYZER ═══[/bold cyan]")
        console.print("[dim]Reconstructs pseudo-source from traces[/dim]\n")

        if not self.hook_events:
            console.print("[yellow]No events[/yellow]")
            return

        analyzer = TraceAnalyzer()

        # Split into traces by time
        current_trace = []
        last_ts = 0
        for evt in self.hook_events:
            if evt.get("type") != "call":
                continue
            ts = evt.get("ts", 0) / 1000.0
            if last_ts and ts - last_ts > 1.0:  # gap > 1s
                analyzer.traces.append(current_trace)
                current_trace = []
            current_trace.append(evt)
            last_ts = ts

        if current_trace:
            analyzer.traces.append(current_trace)

        if not analyzer.traces:
            console.print("[yellow]No call traces[/yellow]")
            return

        report = analyzer.report()

        console.print(f"[cyan]Traces: {report['total_traces']}[/cyan]")
        console.print(f"[cyan]Avg length: {report['avg_trace_length']:.1f}[/cyan]\n")

        # Top patterns
        console.print("[yellow]Top patterns:[/yellow]")
        for p in report["top_patterns"][:10]:
            pat = " → ".join(p["pattern"])
            console.print(f"  [{p['count']}x] {pat[:70]}")

        # Reconstruct one
        if analyzer.traces:
            console.print("\n[yellow]Pseudo-source (from first trace):[/yellow]")
            source = analyzer.reconstruct_pseudo_source(analyzer.traces[0])
            for line in source.split("\n")[:20]:
                console.print(f"  [cyan]{line}[/cyan]")

    # ============ SOURCE MAPPER ============
    def cmd_source_mapper(self):
        from deep_understanding.source_mapper import SourceMapper

        console.print("[bold cyan]═══ SOURCE MAPPER ═══[/bold cyan]")
        console.print("[dim]Maps symbols to binary addresses[/dim]\n")

        mapper = SourceMapper()

        # Load from symbols
        if self.symbols:
            mapper.load_pdb_symbols(self.symbols)
            console.print(f"[green]Loaded {len(self.symbols)} symbols[/green]")

        # Load from RTTI
        if hasattr(self, "_rtti_classes") and self._rtti_classes:
            mapper.load_from_rtti(self._rtti_classes)
            console.print(f"[green]Loaded {len(self._rtti_classes)} RTTI classes[/green]")

        stats = mapper.stats()
        console.print(f"\n[cyan]Total symbols: {stats['symbols']}[/cyan]")

        if not stats["symbols"]:
            console.print("[yellow]No symbols loaded. Try [3] Extract Symbols or [12] RTTI[/yellow]")

    # ============ FULL DEEP ANALYSIS ============
    def cmd_deep_analysis(self):
        """Combined deep analysis pipeline"""
        from deep_understanding.behavior_tracer import BehaviorTracer
        from deep_understanding.api_correlator import APICorrelator
        from deep_understanding.meaning_extractor import MeaningExtractor
        from deep_understanding.live_semantic import LiveSemantic
        from deep_understanding.trace_analyzer import TraceAnalyzer

        console.print("[bold magenta]═══════════════════════════════════════[/bold magenta]")
        console.print("[bold magenta]   FULL DEEP UNDERSTANDING ANALYSIS    [/bold magenta]")
        console.print("[bold magenta]═══════════════════════════════════════[/bold magenta]")
        console.print("")

        if not self.hook_events:
            console.print("[yellow]⚠ No hook events. Do this first:[/yellow]")
            console.print("  1. [22] Launch Game")
            console.print("  2. [20] Hook Everything")
            console.print("  3. Play for a few minutes")
            console.print("  4. Come back here")
            return

        console.print(f"[cyan]Analyzing {len(self.hook_events)} events...[/cyan]\n")

        # 1. Behavior
        tracer = BehaviorTracer()
        for evt in self.hook_events:
            if evt.get("type") == "call":
                tracer.record_call(evt.get("name", "?"),
                                    evt.get("address", 0))

        # 2. APIs
        correlator = APICorrelator()
        for evt in self.hook_events:
            if evt.get("type") == "api":
                key = evt.get("caller", "?")
                api = f"{evt.get('dll')}!{evt.get('fn')}"
                correlator.add_call(key, api)

        # 3. Meanings
        extractor = MeaningExtractor()
        meanings = extractor.extract(
            tracer.report(),
            correlator.report() if correlator.function_apis else None,
        )

        # 4. Semantics
        sem = LiveSemantic()
        for evt in self.hook_events:
            sem.process_event(evt)

        # 5. Traces
        analyzer = TraceAnalyzer()
        current = []
        last_ts = 0
        for evt in self.hook_events:
            if evt.get("type") != "call":
                continue
            ts = evt.get("ts", 0) / 1000.0
            if last_ts and ts - last_ts > 1.0:
                if current:
                    analyzer.traces.append(current)
                    current = []
            current.append(evt)
            last_ts = ts
        if current:
            analyzer.traces.append(current)

        # ===== REPORT =====
        console.print("[bold]📊 Summary[/bold]")
        console.print(f"  Functions: {tracer.report()['total_functions_traced']}")
        console.print(f"  API correlations: {len(correlator.function_apis)}")
        console.print(f"  Meanings extracted: {len(meanings)}")
        console.print(f"  Current state: {sem.report()['current_state']}")
        console.print(f"  Traces: {analyzer.report()['total_traces']}")

        # Top meanings
        if meanings:
            console.print("\n[bold]🎯 Top Functions by Meaning[/bold]")
            from rich.table import Table
            t = Table()
            t.add_column("Name", style="green")
            t.add_column("Role", style="cyan")
            t.add_column("Calls", style="yellow", justify="right")
            for m in meanings[:15]:
                t.add_row(
                    m["suggested_name"][:30],
                    m.get("role", "?")[:20],
                    str(m.get("call_count", 0)),
                )
            console.print(t)

        # Save everything
        import json
        out_dir = DXG_ROOT / "reports"
        out_dir.mkdir(parents=True, exist_ok=True)

        combined = {
            "behavior": tracer.report(),
            "api_correlations": correlator.report(),
            "meanings": meanings,
            "semantics": sem.report(),
            "traces": analyzer.report(),
        }
        path = out_dir / "deep_analysis.json"
        path.write_text(json.dumps(combined, indent=2, default=str), encoding="utf-8")
        console.print(f"\n[green]✓ Full report saved: {path}[/green]")

    # Attach
    DXG.cmd_behavior_trace = cmd_behavior_trace
    DXG.cmd_api_correlate = cmd_api_correlate
    DXG.cmd_extract_meaning = cmd_extract_meaning
    DXG.cmd_live_semantic = cmd_live_semantic
    DXG.cmd_trace_analysis = cmd_trace_analysis
    DXG.cmd_source_mapper = cmd_source_mapper
    DXG.cmd_deep_analysis = cmd_deep_analysis

    return DXG
