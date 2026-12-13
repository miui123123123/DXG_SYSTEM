"""
BSim Matcher - Reimplements Ghidra's BSim technique

BSim (Behavior Similarity) matches functions by:
1. Vectorizing function bytes/features
2. Using locality-sensitive hashing (LSH)
3. Comparing via cosine similarity

Reference: ghidra/Features/BSim
"""
import math
import hashlib
import struct
from collections import Counter


class BSimFeature:
    """A feature vector for a function"""

    def __init__(self, code_bytes):
        self.bytes = code_bytes
        self.vector = self._vectorize()

    def _vectorize(self, dim=128):
        """
        Convert function to fixed-dim vector
        Uses byte frequency + opcode n-grams
        """
        vec = [0.0] * dim

        # Byte frequency (64 dims)
        if self.bytes:
            c = Counter(self.bytes)
            total = len(self.bytes)
            for b, count in c.items():
                vec[b % 64] += count / total

        # Bigram frequency (64 dims)
        for i in range(len(self.bytes) - 1):
            bigram = (self.bytes[i] << 8) | self.bytes[i+1]
            vec[64 + (bigram % 64)] += 1

        # Normalize
        norm = math.sqrt(sum(x*x for x in vec)) or 1.0
        return [x / norm for x in vec]

    def cosine(self, other):
        """Cosine similarity"""
        dot = sum(a*b for a, b in zip(self.vector, other.vector))
        return dot  # Already normalized


class BSimMatcher:
    """Fuzzy function matching like Ghidra BSim"""

    def __init__(self):
        self.entries = []  # [(name, library, feature)]

    def add_function(self, name, code_bytes, library="unknown"):
        """Add a function to the BSim index"""
        feature = BSimFeature(code_bytes)
        self.entries.append({
            "name": name,
            "library": library,
            "feature": feature,
        })
        return len(self.entries) - 1

    def match(self, code_bytes, threshold=0.85, max_results=10):
        """Find similar functions"""
        target = BSimFeature(code_bytes)
        results = []

        for entry in self.entries:
            sim = target.cosine(entry["feature"])
            if sim >= threshold:
                results.append({
                    "name": entry["name"],
                    "library": entry["library"],
                    "similarity": round(sim, 4),
                })

        return sorted(results, key=lambda x: -x["similarity"])[:max_results]

    def bulk_add(self, functions):
        """Add many functions"""
        for f in functions:
            name = f.get("name", "unknown")
            code = f.get("bytes", b"")
            lib = f.get("library", "unknown")
            if code:
                self.add_function(name, code, lib)
        return len(self.entries)

    def stats(self):
        return {"entries": len(self.entries)}
