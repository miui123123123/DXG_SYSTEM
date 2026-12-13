"""
Deep Search - Multi-layer search engine
Searches across: memory, strings, symbols, functions, RTTI, DLLs, hook events
"""
import re
import struct
from collections import defaultdict


class DeepSearch:
    """Unified multi-layer search"""

    def __init__(self, dxg_instance):
        self.dxg = dxg_instance
        self.results = []

    def search_all(self, query, max_results=200):
        """Search EVERYTHING"""
        self.results = []
        q = query.strip()
        if not q:
            return []

        # Hex pattern?
        if self._is_hex_pattern(q):
            self._search_hex(q, max_results)
        # Address?
        elif self._is_address(q):
            self._search_address(q, max_results)
        # Regular text
        else:
            self._search_text(q, max_results)

        return self.results

    def _is_hex_pattern(self, q):
        """Check if query is a hex byte pattern"""
        parts = q.split()
        if len(parts) < 2:
            return False
        for p in parts:
            if p == "??":
                continue
            if not re.match(r"^[0-9a-fA-F]{1,2}$", p):
                return False
        return True

    def _is_address(self, q):
        return bool(re.match(r"^(0x)?[0-9a-fA-F]{6,16}$", q))

    # ============================================================
    # SEARCH: HEX PATTERN
    # ============================================================
    def _search_hex(self, pattern, max_results):
        from core.sigmatch import SignatureMatcher
        sm = SignatureMatcher()
        if not self.dxg.scanner:
            return
        hits = sm.scan(self.dxg.scanner, pattern)
        for h in hits[:max_results]:
            self.results.append({
                "layer": "memory_hex",
                "addr": hex(h["addr"]),
                "region": h["region"],
                "pattern": pattern,
                "score": 100,
            })

    # ============================================================
    # SEARCH: ADDRESS
    # ============================================================
    def _search_address(self, q, max_results):
        try:
            addr = int(q, 16) if q.startswith("0x") else int(q, 16)
        except ValueError:
            return

        # Check symbols
        for s in getattr(self.dxg, "symbols", []):
            try:
                s_addr = int(s.get("addr", 0))
                if s_addr == addr:
                    self.results.append({
                        "layer": "symbol",
                        "addr": hex(addr),
                        "name": s.get("name"),
                        "score": 100,
                    })
            except Exception:
                pass

        # Check hook events
        for e in getattr(self.dxg, "hook_events", []):
            e_addr = e.get("address", "")
            if e_addr and str(addr) in e_addr:
                self.results.append({
                    "layer": "hook",
                    "addr": e_addr,
                    "name": e.get("name"),
                    "score": 80,
                })

        # Read memory at address
        if self.dxg.scanner:
            try:
                data = self.dxg.scanner.read(addr, 64)
                self.results.append({
                    "layer": "memory_read",
                    "addr": hex(addr),
                    "bytes": data.hex(),
                    "score": 50,
                })
            except Exception:
                pass

    # ============================================================
    # SEARCH: TEXT
    # ============================================================
    def _search_text(self, q, max_results):
        ql = q.lower()
        patterns = [ql.encode("ascii", "ignore"), ql.encode("utf-16-le", "ignore")]

        # 1. Memory strings
        if self.dxg.scanner:
            hits = 0
            for region in self.dxg.scanner.list_regions(max_size=16*1024*1024)[:30]:
                data = self.dxg.scanner.read(region["start"], min(region["size"], 4*1024*1024))
                for pattern in patterns:
                    if not pattern:
                        continue
                    idx = 0
                    while True:
                        idx = data.lower().find(pattern, idx)
                        if idx < 0:
                            break
                        self.results.append({
                            "layer": "memory_string",
                            "addr": hex(region["start"] + idx),
                            "region": region["path"],
                            "pattern": q,
                            "score": 70,
                        })
                        idx += 1
                        hits += 1
                        if hits >= max_results // 2:
                            break
                    if hits >= max_results // 2:
                        break
                if hits >= max_results // 2:
                    break

        # 2. Symbols
        for s in getattr(self.dxg, "symbols", [])[:5000]:
            name = s.get("name", "")
            if ql in name.lower():
                self.results.append({
                    "layer": "symbol",
                    "addr": s.get("addr"),
                    "name": name,
                    "score": 90,
                })

        # 3. Hook events
        for e in getattr(self.dxg, "hook_events", [])[:5000]:
            name = e.get("name", "")
            if ql in name.lower():
                self.results.append({
                    "layer": "hook",
                    "name": name,
                    "addr": e.get("address"),
                    "score": 60,
                })

        # 4. Decompiled source
        from utils.paths import DXG_ROOT
        decompiled = DXG_ROOT / "decompiled"
        if decompiled.exists():
            for f in decompiled.rglob("*.c"):
                try:
                    content = f.read_text(encoding="utf-8", errors="ignore")
                    if ql in content.lower():
                        self.results.append({
                            "layer": "decompiled",
                            "file": str(f.name),
                            "score": 85,
                        })
                except Exception:
                    pass

    def group_results(self):
        """Group by layer"""
        groups = defaultdict(list)
        for r in self.results:
            groups[r["layer"]].append(r)
        return dict(groups)

    def report(self):
        return {
            "total": len(self.results),
            "by_layer": {k: len(v) for k, v in self.group_results().items()},
            "results": self.results[:100],
        }
