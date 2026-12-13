"""
Function Enumerator - Finds ALL functions in a binary
Combines multiple techniques: FLIRT, RTTI, symbols, heuristic
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class FunctionEnumerator:
    def __init__(self, disasm=None):
        self.disasm = disasm
        self.functions = []

    def from_symbols(self, symbols):
        for s in symbols:
            self.functions.append({
                "addr": s.get("addr"),
                "name": s.get("name", "unknown"),
                "size": 0,
                "source": "symbol_table",
                "type": s.get("type", "unknown"),
            })

    def from_flirt(self, matches):
        for m in matches:
            self.functions.append({
                "addr": m.get("addr"),
                "name": m.get("name", "unknown"),
                "size": m.get("size", 0),
                "source": "FLIRT",
                "type": "library",
            })

    def from_rtti(self, classes):
        for c in classes:
            self.functions.append({
                "addr": c.get("addr"),
                "name": c.get("name", "unknown"),
                "size": 0,
                "source": "RTTI",
                "type": "class",
            })

    def heuristic_scan(self, scanner, max_regions=30):
        """
        Heuristic function detection:
        - Look for function prologues
        - Track call targets
        """
        if not self.disasm or not self.disasm.cs:
            return 0

        # x86_64 function prologues
        PROLOGUES = [
            b"\x55\x48\x89\xe5",           # push rbp; mov rbp, rsp
            b"\x55\x48\x8b\xec",           # push rbp; mov rbp, rsp (MSVC)
            b"\x48\x89\x5c\x24",           # mov [rsp+..], rbx
            b"\x48\x83\xec",               # sub rsp, X
            b"\x40\x53",                   # push rbx
            b"\x40\x55",                   # push rbp
            b"\x40\x56",                   # push rsi
            b"\x40\x57",                   # push rdi
        ]

        found = 0
        for region in scanner.list_regions()[:max_regions]:
            # Only code regions
            if region.get("size", 0) > 32 * 1024 * 1024:
                continue
            data = scanner.read(region["start"], min(region["size"], 8 * 1024 * 1024))
            if len(data) < 64:
                continue

            for prologue in PROLOGUES:
                idx = 0
                while True:
                    idx = data.find(prologue, idx)
                    if idx < 0:
                        break
                    # Check if not already found
                    addr = region["start"] + idx
                    if not any(f["addr"] == addr for f in self.functions):
                        self.functions.append({
                            "addr": addr,
                            "name": f"sub_{addr:x}",
                            "size": 0,
                            "source": "heuristic",
                            "type": "function",
                        })
                        found += 1
                    idx += 1
                    if found > 50000:
                        return found
        return found

    def deduplicate(self):
        """Remove duplicates by address"""
        seen = set()
        unique = []
        for f in self.functions:
            key = f.get("addr")
            if key in seen:
                continue
            seen.add(key)
            unique.append(f)
        self.functions = unique
        return len(unique)

    def save(self, name="functions.json"):
        import json
        out = Path(__file__).resolve().parent.parent.parent / "output" / "reports" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            json.dumps(self.functions, indent=2, default=str),
            encoding="utf-8"
        )
        return out

    def stats(self):
        by_source = {}
        by_type = {}
        for f in self.functions:
            s = f.get("source", "?")
            t = f.get("type", "?")
            by_source[s] = by_source.get(s, 0) + 1
            by_type[t] = by_type.get(t, 0) + 1
        return {
            "total": len(self.functions),
            "by_source": by_source,
            "by_type": by_type,
        }
