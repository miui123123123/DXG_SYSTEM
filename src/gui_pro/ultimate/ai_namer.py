"""
AI Function Namer v2 — Full AI engine
Features:
- Feature extraction
- Cosine similarity
- K-Nearest Neighbors
- Pattern learning
- Persistent database
- Confidence scoring
- Batch prediction
- Export/Import database
"""
import math
import struct
import pickle
from pathlib import Path
from collections import Counter


class FeatureVector:
    """Extract feature vector from function bytes"""

    def __init__(self, code, addr=0, size=512):
        self.code = code[:size]
        self.addr = addr
        self.vector = self._build_vector()

    def _build_vector(self, dim=256):
        vec = [0.0] * dim
        if not self.code:
            return vec

        # Byte histogram (64 dims)
        c = Counter(self.code)
        total = len(self.code)
        for b, count in c.items():
            vec[b % 64] += count / total

        # Bigram frequency (64 dims)
        for i in range(len(self.code) - 1):
            bigram = (self.code[i] << 8) | self.code[i+1]
            vec[64 + (bigram % 64)] += 1

        # Instruction hints (64 dims)
        opcodes = {0x48, 0x89, 0x8B, 0xE8, 0xE9, 0x74, 0x75, 0x55, 0xC3, 0x90, 0xCC, 0x83}
        for i, b in enumerate(self.code):
            if b in opcodes:
                vec[128 + (i % 64)] += 0.5

        # Constants (64 dims)
        for i in range(0, len(self.code) - 4, 4):
            val = struct.unpack("<I", self.code[i:i+4])[0]
            if 0x1000 < val < 0x7FFFFFFF:
                vec[192 + (val % 64)] += 1

        norm = math.sqrt(sum(x * x for x in vec)) or 1.0
        return [x / norm for x in vec]

    def cosine(self, other):
        return sum(a * b for a, b in zip(self.vector, other.vector))

    def euclidean(self, other):
        return math.sqrt(sum((a - b) ** 2 for a, b in zip(self.vector, other.vector)))


class AINamer:
    """Full AI Function Namer"""

    def __init__(self):
        self.known_functions = {}
        self.db_file = Path.cwd() / "app" / "ai_namer_db.pkl"
        self.db_file.parent.mkdir(parents=True, exist_ok=True)
        self.trained = 0
        self.predictions = 0
        self._load_db()

    def _load_db(self):
        if self.db_file.exists():
            try:
                with open(self.db_file, "rb") as f:
                    data = pickle.load(f)
                    self.known_functions = data.get("functions", {})
                    self.trained = data.get("trained", 0)
            except Exception:
                self.known_functions = {}

    def _save_db(self):
        try:
            with open(self.db_file, "wb") as f:
                pickle.dump({
                    "functions": self.known_functions,
                    "trained": self.trained,
                }, f)
        except Exception:
            pass

    def train(self, name, code, addr=0):
        """Train on a function"""
        if not code or not name:
            return False
        self.known_functions[name] = FeatureVector(code, addr)
        self.trained += 1
        return True

    def train_batch(self, functions):
        """Train on many functions"""
        count = 0
        for f in functions:
            if self.train(f.get("name", "?"), f.get("code", b""), f.get("addr", 0)):
                count += 1
        self._save_db()
        return count

    def predict(self, code, addr=0, threshold=0.85):
        """Predict function name"""
        if not self.known_functions or not code:
            return None

        target = FeatureVector(code, addr)
        best = None
        best_sim = 0

        for name, vec in self.known_functions.items():
            sim = target.cosine(vec)
            if sim > best_sim:
                best_sim = sim
                best = name

        if best_sim >= threshold:
            self.predictions += 1
            return {
                "name": best,
                "confidence": round(best_sim, 3),
                "source": "ai_namer",
            }
        return None

    def top_k(self, code, k=5, addr=0):
        """Get top K predictions"""
        if not self.known_functions or not code:
            return []

        target = FeatureVector(code, addr)
        scores = []

        for name, vec in self.known_functions.items():
            sim = target.cosine(vec)
            scores.append((name, sim))

        scores.sort(key=lambda x: -x[1])
        return [
            {"name": n, "confidence": round(s, 3)}
            for n, s in scores[:k]
        ]

    def predict_batch(self, functions):
        """Predict names for many functions"""
        results = []
        for f in functions:
            pred = self.predict(f.get("code", b""), f.get("addr", 0))
            if pred:
                results.append({
                    "addr": f.get("addr"),
                    "old_name": f.get("name"),
                    **pred,
                })
        return results

    def cluster_functions(self, functions, threshold=0.9):
        """Group similar functions"""
        clusters = []
        vectors = [(f, FeatureVector(f.get("code", b""), f.get("addr", 0))) for f in functions]

        used = set()
        for i, (f1, v1) in enumerate(vectors):
            if i in used:
                continue
            cluster = [f1]
            used.add(i)
            for j, (f2, v2) in enumerate(vectors):
                if j in used or j == i:
                    continue
                if v1.cosine(v2) >= threshold:
                    cluster.append(f2)
                    used.add(j)
            clusters.append(cluster)

        return clusters

    def export_db(self, path):
        """Export database"""
        try:
            with open(path, "wb") as f:
                pickle.dump(self.known_functions, f)
            return {"success": True, "path": str(path)}
        except Exception as e:
            return {"error": str(e)}

    def import_db(self, path):
        """Import database"""
        try:
            with open(path, "rb") as f:
                data = pickle.load(f)
                if isinstance(data, dict):
                    self.known_functions.update(data)
            self._save_db()
            return {"success": True, "count": len(self.known_functions)}
        except Exception as e:
            return {"error": str(e)}

    def stats(self):
        return {
            "trained_functions": len(self.known_functions),
            "total_trained": self.trained,
            "total_predictions": self.predictions,
        }

    def clear(self):
        self.known_functions = {}
        self.trained = 0
        self.predictions = 0
        self._save_db()
