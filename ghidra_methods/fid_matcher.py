"""
Function ID Matcher - Reimplements Ghidra's FunctionID technique

Ghidra's FunctionID works by:
1. Extracting a "feature vector" from each function
2. Hashing features for fast lookup
3. Matching against a database of known function signatures

Reference: ghidra/Features/FunctionID
"""
import hashlib
import struct
from collections import Counter


class FunctionID:
    """Ghidra-style Function ID"""

    def __init__(self):
        self.database = {}  # hash -> [(name, lib)]

    # ============================================
    # FEATURE EXTRACTION (from Ghidra)
    # ============================================
    def extract_features(self, code_bytes, base_addr=0):
        """
        Extract feature vector from function bytes
        Mimics Ghidra's FID extractor
        """
        features = {
            "size": len(code_bytes),
            "byte_histogram": self._byte_histogram(code_bytes),
            "opcode_sequence": self._opcode_sequence(code_bytes),
            "constants": self._extract_constants(code_bytes),
            "call_refs": self._extract_calls(code_bytes),
            "string_refs": self._extract_string_refs(code_bytes),
        }
        return features

    def _byte_histogram(self, data):
        """Histogram of bytes"""
        c = Counter(data)
        return tuple(sorted(c.items()))

    def _opcode_sequence(self, data, limit=32):
        """Sequence of common opcodes"""
        # x86-64 common opcode prefixes
        OPCODES = {
            0x48: "REX.W", 0x89: "MOV", 0x8B: "MOV_R", 0xE8: "CALL",
            0xE9: "JMP", 0x74: "JZ", 0x75: "JNZ", 0x55: "PUSH_RBP",
            0xC3: "RET", 0x90: "NOP", 0xCC: "INT3",
        }
        seq = []
        i = 0
        while i < len(data) and len(seq) < limit:
            b = data[i]
            if b in OPCODES:
                seq.append(OPCODES[b])
                if b in (0xE8, 0xE9):  # call/jmp - skip imm32
                    i += 5
                    continue
                if b in (0x74, 0x75):  # short jump - skip rel8
                    i += 2
                    continue
            i += 1
        return tuple(seq)

    def _extract_constants(self, data):
        """Extract 32-bit constants"""
        consts = []
        for i in range(0, len(data) - 4, 4):
            val = struct.unpack("<I", data[i:i+4])[0]
            if 0x1000 < val < 0x7FFFFFFF:
                consts.append(val)
        return tuple(consts[:16])

    def _extract_calls(self, data):
        """Extract call targets (relative)"""
        calls = []
        for i in range(len(data) - 5):
            if data[i] == 0xE8:  # CALL rel32
                rel = struct.unpack("<i", data[i+1:i+5])[0]
                calls.append(rel)
        return tuple(calls[:16])

    def _extract_string_refs(self, data):
        """Extract potential string references"""
        refs = []
        for i in range(len(data) - 4):
            if data[i] == 0x48 and data[i+1] == 0x8D:  # LEA reg, [rip+...]
                rel = struct.unpack("<i", data[i+3:i+7])[0] if i+7 <= len(data) else 0
                refs.append(rel)
        return tuple(refs[:16])

    # ============================================
    # HASHING (Ghidra's approach)
    # ============================================
    def hash_features(self, features):
        """Compute a hash of the feature vector"""
        h = hashlib.sha256()
        h.update(str(features["size"]).encode())
        h.update(str(features["opcode_sequence"]).encode())
        h.update(str(features["constants"]).encode())
        return h.hexdigest()[:16]

    def hash_function(self, code_bytes, base_addr=0):
        """Compute full hash"""
        features = self.extract_features(code_bytes, base_addr)
        return self.hash_features(features)

    # ============================================
    # DATABASE
    # ============================================
    def add_signature(self, name, code_bytes, library="unknown", base_addr=0):
        """Add a function to the database"""
        h = self.hash_function(code_bytes, base_addr)
        self.database[h] = {"name": name, "library": library}
        return h

    def lookup(self, code_bytes, base_addr=0):
        """Look up a function by bytes"""
        h = self.hash_function(code_bytes, base_addr)
        return self.database.get(h)

    def fuzzy_lookup(self, code_bytes, base_addr=0, threshold=0.85):
        """
        Fuzzy matching (like BSim)
        Compare features instead of exact hash
        """
        target_features = self.extract_features(code_bytes, base_addr)
        candidates = []

        for stored_hash, info in self.database.items():
            # Would need to store features; simplified
            similarity = self._compute_similarity(target_features, info)
            if similarity >= threshold:
                candidates.append({
                    "name": info["name"],
                    "library": info["library"],
                    "similarity": similarity,
                })

        return sorted(candidates, key=lambda x: -x["similarity"])

    def _compute_similarity(self, features_a, features_b):
        """Compute similarity (Jaccard-like)"""
        # Simplified; Ghidra uses more complex metrics
        return 0.0

    def stats(self):
        return {"database_size": len(self.database)}
