"""Pattern AI - ML-based pattern recognition"""
from collections import Counter
import re


class PatternAI:
    def __init__(self):
        self.known_patterns = {}

    def learn_from_bytes(self, data, label):
        """Learn a byte pattern"""
        # Simple: store hash
        h = hash(data[:64])
        self.known_patterns[h] = label
        return h

    def classify(self, data):
        """Classify bytes"""
        h = hash(data[:64])
        return self.known_patterns.get(h, "unknown")

    def find_similar(self, target, samples):
        """Find similar patterns"""
        results = []
        for name, data in samples.items():
            similarity = self._jaccard(target, data)
            results.append({"name": name, "similarity": similarity})
        return sorted(results, key=lambda x: -x["similarity"])

    def _jaccard(self, a, b):
        sa = set(a[:256])
        sb = set(b[:256])
        if not sa or not sb:
            return 0
        return len(sa & sb) / len(sa | sb)
