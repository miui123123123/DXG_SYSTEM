"""AI Engine - Entropy + Pointer + Float Detection"""
import math
import struct
from collections import Counter


class AIEngine:
    def entropy(self, data):
        if not data:
            return 0
        c = Counter(data)
        n = len(data)
        return -sum((v / n) * math.log2(v / n) for v in c.values())

    def pointers(self, data, base, limit=20):
        hits = []
        for i in range(0, len(data) - 8, 8):
            v = int.from_bytes(data[i:i + 8], "little")
            if 0x10000 < v < 0x7FFFFFFFFFFF and v % 8 == 0:
                hits.append({"off": i, "val": hex(v), "addr": hex(base + i)})
                if len(hits) >= limit:
                    break
        return hits

    def floats(self, data, base, limit=20):
        hits = []
        for i in range(0, len(data) - 4, 4):
            f = struct.unpack("<f", data[i:i + 4])[0]
            if 0.01 < abs(f) < 1e6 and not math.isnan(f):
                if abs(f - int(f)) < 0.001:
                    hits.append({"off": i, "val": f, "addr": hex(base + i)})
                    if len(hits) >= limit:
                        break
        return hits

    def analyze(self, scanner, max_regions=100):
        out = []
        for r in scanner.list_regions()[:max_regions]:
            data = scanner.read(r["start"], min(r["size"], 1024 * 1024))
            if len(data) < 256:
                continue
            ent = self.entropy(data[:4096])
            out.append({
                "base": hex(r["start"]),
                "size": r["size"],
                "path": r["path"],
                "entropy": round(ent, 3),
                "type": "code" if ent > 6.5 else "data",
                "pointers": self.pointers(data[:8192], r["start"]),
                "floats": self.floats(data[:8192], r["start"]),
            })
        return out
