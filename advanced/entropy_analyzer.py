"""Entropy Analyzer - Detect encryption/packing"""
import math
from collections import Counter


class EntropyAnalyzer:
    def entropy(self, data):
        if not data:
            return 0
        c = Counter(data)
        n = len(data)
        return -sum((v/n) * math.log2(v/n) for v in c.values())

    def analyze_region(self, data, base_addr=0, block_size=256):
        """Analyze entropy in blocks"""
        results = []
        for i in range(0, len(data), block_size):
            block = data[i:i+block_size]
            if len(block) < 32:
                break
            ent = self.entropy(block)
            results.append({
                "offset": hex(base_addr + i),
                "entropy": round(ent, 3),
                "type": self._classify(ent),
            })
        return results

    def _classify(self, ent):
        if ent > 7.5:
            return "encrypted_or_compressed"
        elif ent > 6.5:
            return "code_or_compressed"
        elif ent > 4.0:
            return "structured_data"
        else:
            return "plain_data"

    def find_high_entropy(self, data, threshold=7.0, min_size=256):
        """Find high-entropy regions"""
        regions = []
        current_start = None

        BLOCK = 256
        for i in range(0, len(data), BLOCK):
            block = data[i:i+BLOCK]
            if len(block) < 64:
                break
            ent = self.entropy(block)
            if ent > threshold:
                if current_start is None:
                    current_start = i
            else:
                if current_start is not None:
                    if i - current_start >= min_size:
                        regions.append({
                            "start": hex(current_start),
                            "size": i - current_start,
                        })
                    current_start = None

        return regions
