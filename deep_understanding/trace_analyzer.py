"""
Trace Analyzer - يحلل traces لتوليد source map

Input: sequences of calls (Frida traces)
Output: pseudo-source code with semantic names
"""
import time
from collections import defaultdict, deque


class TraceAnalyzer:
    """Analyze execution traces to reconstruct semantics"""

    def __init__(self):
        self.traces = []  # list of call sequences
        self.current_trace = []
        self.max_trace_depth = 100

    def start_trace(self):
        """Start a new trace"""
        self.current_trace = []

    def record(self, event):
        """Record an event"""
        self.current_trace.append({
            "ts": time.time(),
            "name": event.get("name"),
            "args": event.get("args", []),
            "ret": event.get("ret"),
        })

        if len(self.current_trace) >= self.max_trace_depth:
            self.end_trace()

    def end_trace(self):
        """End current trace"""
        if self.current_trace:
            self.traces.append(self.current_trace)
            self.current_trace = []

    # ============================================
    # ANALYSIS
    # ============================================
    def find_patterns(self):
        """Find common patterns in traces"""
        # Count sequences of 3 calls
        trigrams = defaultdict(int)

        for trace in self.traces:
            for i in range(len(trace) - 2):
                key = (
                    trace[i]["name"],
                    trace[i+1]["name"],
                    trace[i+2]["name"],
                )
                trigrams[key] += 1

        top = sorted(trigrams.items(), key=lambda x: -x[1])[:50]
        return [{"pattern": list(k), "count": v} for k, v in top]

    def find_loop(self, trace):
        """Detect loops in a trace"""
        names = [e["name"] for e in trace]
        # Simple loop: same function repeated
        for i in range(len(names) - 4):
            if names[i] == names[i+2] == names[i+4]:
                return {
                    "start": i,
                    "func": names[i],
                    "iterations": (len(names) - i) // 2,
                }
        return None

    def reconstruct_pseudo_source(self, trace):
        """Reconstruct pseudo-source from a trace"""
        lines = []
        lines.append("// Trace-reconstructed pseudo-source")
        lines.append("")
        lines.append("void main() {")

        # Find loops first
        i = 0
        while i < len(trace):
            event = trace[i]
            name = event.get("name", "unknown")

            # Check for loop
            if i + 3 < len(trace):
                if trace[i]["name"] == trace[i+1]["name"] == trace[i+2]["name"]:
                    lines.append(f"    // LOOP: {name} repeated")
                    lines.append(f"    while (condition) {{")
                    lines.append(f"        {name}();")
                    lines.append(f"    }}")
                    # Skip repetitions
                    j = i + 1
                    while j < len(trace) and trace[j]["name"] == name:
                        j += 1
                    i = j
                    continue

            # Normal call
            args_str = ", ".join(str(a) for a in event.get("args", [])[:3])
            lines.append(f"    {name}({args_str});")
            i += 1

        lines.append("}")
        return "\n".join(lines)

    def report(self):
        return {
            "total_traces": len(self.traces),
            "avg_trace_length": (
                sum(len(t) for t in self.traces) / max(len(self.traces), 1)
            ),
            "top_patterns": self.find_patterns(),
        }
