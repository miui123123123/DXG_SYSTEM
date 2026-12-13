"""
Relation Engine - Finds causal relationships between events
"عندما يضغط الزر X، يحصل Y"
"""
import time
from collections import defaultdict


class RelationEngine:
    """Finds and scores event relationships"""

    def __init__(self, quantum_state):
        self.state = quantum_state
        self.relations = defaultdict(float)  # (A, B) -> strength
        self.causal_chains = []

    def analyze_clicks(self):
        """
        Analyze: when a click happens, which functions follow within 500ms?
        """
        clicks = self.state.clicks
        calls = self.state.functions_recent

        for click in clicks[-200:]:
            click_ts = click["ts"]
            vkey = click["vkey"]

            # Find calls within 500ms after click
            following = [
                c for c in calls
                if 0 <= c["ts"] - click_ts <= 0.5
            ]

            for c in following:
                key = (f"vkey:{vkey}", f"call:{c['name']}")
                self.relations[key] += 1.0

    def analyze_api_sequences(self):
        """
        Find: API A -> API B patterns (common sequences)
        """
        seqs = self.state.api_sequences
        for i in range(len(seqs) - 1):
            a = seqs[i]["api"]
            b = seqs[i+1]["api"]
            if abs(seqs[i+1]["ts"] - seqs[i]["ts"]) < 1.0:
                self.relations[(f"api:{a}", f"api:{b}")] += 1.0

    def analyze_hot_addresses(self):
        """
        Addresses accessed together = related
        """
        hot = list(self.state.hot_addresses)[:100]
        # Simple: any two hot addresses accessed within 100ms are related
        recent = self.state.functions_recent[-200:]
        # (In a real engine, we'd track memory access timestamps)
        for i in range(len(hot) - 1):
            a = hot[i]
            b = hot[i+1]
            self.relations[(f"mem:{hex(a)}", f"mem:{hex(b)}")] += 0.5

    def build_chains(self):
        """Build causal chains: A → B → C"""
        # Top relations
        top = sorted(self.relations.items(), key=lambda x: -x[1])[:200]
        chains = []
        # Simple: for each relation, look for a 3rd element
        rel_dict = {k: v for k, v in top}
        for (a, b), ab_score in top[:50]:
            for (b2, c), bc_score in top:
                if b2 == b:
                    combined = ab_score * bc_score
                    chains.append({
                        "chain": [a, b, c],
                        "score": combined,
                    })
        chains.sort(key=lambda x: -x["score"])
        self.causal_chains = chains[:30]
        return self.causal_chains

    def analyze_all(self):
        self.analyze_clicks()
        self.analyze_api_sequences()
        self.analyze_hot_addresses()
        self.build_chains()
        return self.report()

    def report(self):
        top = sorted(self.relations.items(), key=lambda x: -x[1])[:30]
        return {
            "total_relations": len(self.relations),
            "top_relations": [
                {"from": k[0], "to": k[1], "strength": v}
                for k, v in top
            ],
            "chains": self.causal_chains[:15],
        }

    def find_relations_for(self, entity, top_n=20):
        """Find relations involving a specific entity"""
        results = []
        for (a, b), score in self.relations.items():
            if entity in a or entity in b:
                results.append((a, b, score))
        results.sort(key=lambda x: -x[2])
        return results[:top_n]
