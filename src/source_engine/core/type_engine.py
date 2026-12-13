"""
Type Engine - Advanced type inference and propagation
"""
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Set, Optional


@dataclass
class TypeInfo:
    name: str
    size: int = 0
    is_pointer: bool = False
    is_array: bool = False
    array_size: int = 0
    confidence: float = 0.5
    sources: List[str] = field(default_factory=list)


class TypeEngine:
    """Advanced type inference"""

    BASE_TYPES = {
        1: "uint8_t",
        2: "uint16_t",
        4: "uint32_t",
        8: "uint64_t",
    }

    TYPE_PATTERNS = {
        # Pattern → type
        "float_add": "float",
        "float_sub": "float",
        "float_mul": "float",
        "float_div": "float",
        "double_add": "double",
        "double_mul": "double",
    }

    def __init__(self):
        self.types = {}  # var → TypeInfo
        self.evidence = defaultdict(list)

    def analyze_instruction(self, idx, mnem, ops):
        """Analyze one instruction for type hints"""
        ops_lower = ops.lower()

        # Detect float operations
        if "movss" in mnem or "addss" in mnem or "mulss" in mnem:
            self._record_hint("float_op", idx, ops, "float", 0.9)
        if "movsd" in mnem or "addsd" in mnem:
            self._record_hint("double_op", idx, ops, "double", 0.9)

        # Size hints
        for hint, size in [("byte", 1), ("word", 2), ("dword", 4), ("qword", 8)]:
            if hint in ops_lower:
                self._record_hint("size", idx, ops, self.BASE_TYPES[size], 0.95)

        # Pointer hints
        if "lea" in mnem:
            # LEA = load effective address → pointer
            parts = [p.strip() for p in ops.split(",")]
            if len(parts) == 2:
                self._record_hint("pointer", idx, parts[0], "ptr", 0.85)

        # String hints
        if "str" in ops_lower or "char" in ops_lower:
            self._record_hint("string", idx, ops, "char*", 0.7)

    def _record_hint(self, kind, idx, target, type_name, confidence):
        """Record a type hint"""
        self.evidence[target].append({
            "kind": kind,
            "type": type_name,
            "confidence": confidence,
            "at": idx,
        })

    def infer(self, var_name):
        """Infer final type for a variable"""
        hints = self.evidence.get(var_name, [])
        if not hints:
            return TypeInfo(name=var_name, confidence=0.3, sources=["default"])

        # Weight by confidence
        votes = defaultdict(float)
        sources = set()
        for hint in hints:
            votes[hint["type"]] += hint["confidence"]
            sources.add(hint["kind"])

        # Pick most voted
        best = max(votes.items(), key=lambda x: x[1])
        total = sum(votes.values())

        return TypeInfo(
            name=best[0],
            confidence=best[1] / total if total > 0 else 0.5,
            sources=list(sources),
        )

    def infer_all(self):
        """Infer types for all variables"""
        for var in self.evidence.keys():
            self.types[var] = self.infer(var)
        return self.types

    def stats(self):
        return {
            "variables": len(self.types),
            "evidence": sum(len(v) for v in self.evidence.values()),
        }
