"""
Function Binder - Links names to memory addresses
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class FunctionBinder:
    def __init__(self, scanner):
        self.scanner = scanner
        self.bindings = []  # [{name, addr, module, type, source}]

    def bind(self, name, addr, module="", kind="unknown", source="manual"):
        entry = {
            "name": name,
            "addr": hex(addr) if isinstance(addr, int) else addr,
            "module": module,
            "kind": kind,
            "source": source,
        }
        self.bindings.append(entry)
        return entry

    def bind_from_exports(self, exports):
        for e in exports:
            self.bind(
                e.get("name", "unknown"),
                e.get("addr", 0),
                module=e.get("module", ""),
                kind="export",
                source="PE_exports",
            )

    def bind_from_flirt(self, matches):
        for m in matches:
            self.bind(
                m.get("name", "unknown"),
                m.get("addr", "0"),
                kind="library",
                source="FLIRT",
            )

    def bind_from_rtti(self, classes):
        for c in classes:
            self.bind(
                c.get("name", "unknown"),
                c.get("addr", "0"),
                kind="class",
                source="RTTI",
            )

    def bind_from_bindiff(self, matches):
        for m in matches:
            if "error" in m:
                continue
            self.bind(
                m.get("name_b", "unknown"),
                m.get("addr_b", "0"),
                kind="matched",
                source="BinDiff",
            )

    def resolve(self, addr):
        """Find name for a given address"""
        addr_hex = hex(addr) if isinstance(addr, int) else addr
        for b in self.bindings:
            if b["addr"] == addr_hex:
                return b
        return None

    def export(self, name="bindings.json"):
        import json
        out = DXG_ROOT / "reports" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(self.bindings, indent=2), encoding="utf-8")
        return out

    def stats(self):
        kinds = {}
        sources = {}
        for b in self.bindings:
            kinds[b["kind"]] = kinds.get(b["kind"], 0) + 1
            sources[b["source"]] = sources.get(b["source"], 0) + 1
        return {"total": len(self.bindings), "by_kind": kinds, "by_source": sources}
