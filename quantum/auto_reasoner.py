"""
Auto Reasoner - Suggests actions based on analysis
"  vkey 0x20    breakpoint  FUNC_401000"
"""
from collections import Counter


class AutoReasoner:
    """Suggests intelligent next actions"""

    def __init__(self, state, relations=None, predictor=None, tagger=None):
        self.state = state
        self.relations = relations
        self.predictor = predictor
        self.tagger = tagger
        self.suggestions = []

    def generate(self):
        """Generate all suggestions"""
        self.suggestions = []
        self._suggest_from_hot()
        self._suggest_from_relations()
        self._suggest_from_predictions()
        self._suggest_from_anomalies()
        self._suggest_from_patterns()
        return self.suggestions

    def _suggest_from_hot(self):
        hot = self.state.top_hot_functions(10)
        for name, score in hot[:3]:
            self.suggestions.append({
                "type": "breakpoint",
                "priority": "high",
                "target": name,
                "reason": f"   (heat={score:.1f})",
                "action": f" breakpoint  {name}",
            })

    def _suggest_from_relations(self):
        if not self.relations:
            return
        top_rels = self.relations.report().get("top_relations", [])
        for rel in top_rels[:3]:
            if rel["from"].startswith("vkey:") and rel["to"].startswith("call:"):
                vkey = rel["from"].split(":")[1]
                func = rel["to"].split(":", 1)[1]
                self.suggestions.append({
                    "type": "hook",
                    "priority": "high",
                    "target": func,
                    "reason": f"   vkey {vkey}  {func}",
                    "action": f" hook  {func}   ",
                })

    def _suggest_from_predictions(self):
        if not self.predictor:
            return
        preds = self.predictor.predict_all(top_n=10)
        for p in preds[:5]:
            if p["prediction"]["confidence"] > 0.7:
                role = p["prediction"]["role"]
                func = p["function"]
                if "crypto" in role:
                    self.suggestions.append({
                        "type": "investigate",
                        "priority": "high",
                        "target": func,
                        "reason": f"   ",
                        "action": f" {func}  hex viewer",
                    })
                elif "network" in role:
                    self.suggestions.append({
                        "type": "investigate",
                        "priority": "medium",
                        "target": func,
                        "reason": f"   ",
                        "action": f" {func}",
                    })

    def _suggest_from_anomalies(self):
        for a in self.state.anomalies[:3]:
            self.suggestions.append({
                "type": "investigate",
                "priority": a.get("priority", "medium"),
                "target": a.get("target", "?"),
                "reason": a.get("reason", "anomaly detected"),
                "action": a.get("action", ""),
            })

    def _suggest_from_patterns(self):
        # Frequent APIs
        top_apis = Counter(self.state.api_calls).most_common(5)
        for api, count in top_apis:
            if "Crypt" in api or "BCrypt" in api:
                self.suggestions.append({
                    "type": "focus",
                    "priority": "high",
                    "target": api,
                    "reason": f" {count}  ()",
                    "action": f" hook  {api}  ",
                })

    def top_suggestions(self, n=10):
        priority_order = {"high": 0, "medium": 1, "low": 2}
        return sorted(
            self.suggestions,
            key=lambda x: priority_order.get(x.get("priority", "low"), 3)
        )[:n]

    def report(self):
        return {
            "total_suggestions": len(self.suggestions),
            "top": self.top_suggestions(10),
        }
