"""
RTTI Linker - Link real names from RTTI + Demangler + Magic Strings
"""
import re


class RTTILinker:
    """Link real names to functions from multiple sources"""

    def __init__(self):
        self.names = {}  # addr → {name, source, confidence}

    # ============================================
    # SOURCE 1: RTTI Classes
    # ============================================
    def add_from_rtti(self, rtti_classes):
        """Add names from RTTI vtable classes"""
        for c in rtti_classes:
            addr = c.get("addr")
            name = c.get("name", "")

            if not addr or not name:
                continue

            # Skip very common/long names
            if len(name) > 200:
                continue

            # Clean up name
            name = name.strip()
            if not name:
                continue

            try:
                a = int(addr, 16) if isinstance(addr, str) else addr
                self.names[a] = {
                    "name": name,
                    "source": "rtti",
                    "confidence": 0.9,
                }
            except (ValueError, TypeError):
                pass

        return len(self.names)

    # ============================================
    # SOURCE 2: Symbols
    # ============================================
    def add_from_symbols(self, symbols):
        """Add names from symbols (PE exports, PDB)"""
        added = 0
        for sym in symbols:
            addr = sym.get("addr")
            name = sym.get("name", "")

            if not addr or not name:
                continue

            try:
                a = int(addr, 16) if isinstance(addr, str) else addr
                if a not in self.names:
                    self.names[a] = {
                        "name": name,
                        "source": "symbol",
                        "confidence": 0.95,
                    }
                    added += 1
            except (ValueError, TypeError):
                pass

        return added

    # ============================================
    # SOURCE 3: Magic Strings
    # ============================================
    def add_from_magic_strings(self, resolved):
        """Add names from magic strings resolution"""
        added = 0
        for func_addr, info in resolved.items():
            if func_addr in self.names:
                # Prefer higher confidence
                if info.get("confidence", 0) > self.names[func_addr].get("confidence", 0):
                    self.names[func_addr] = {
                        "name": info["new_name"],
                        "source": "magic_strings",
                        "confidence": info["confidence"],
                    }
                    added += 1
            else:
                self.names[func_addr] = {
                    "name": info["new_name"],
                    "source": "magic_strings",
                    "confidence": info["confidence"],
                }
                added += 1

        return added

    # ============================================
    # SOURCE 4: Source Files
    # ============================================
    def add_from_source_files(self, file_names):
        """Add names based on source file"""
        added = 0
        for func_addr, info in file_names.items():
            if func_addr not in self.names:
                self.names[func_addr] = {
                    "name": info["new_name"],
                    "source": "source_file",
                    "confidence": info.get("confidence", 0.9),
                }
                added += 1
        return added

    # ============================================
    # RESOLVE
    # ============================================
    def get_name(self, addr):
        """Get best name for an address"""
        # Direct hit
        if addr in self.names:
            return self.names[addr]

        # Nearest
        best = None
        best_dist = float("inf")
        for a, info in self.names.items():
            dist = abs(a - addr)
            if dist < best_dist and dist < 0x1000:
                best = info
                best_dist = dist

        return best

    def resolve_all(self):
        """Return all resolved names"""
        return dict(self.names)

    def report(self):
        from collections import Counter
        sources = Counter(info["source"] for info in self.names.values())
        return {
            "total_names": len(self.names),
            "by_source": dict(sources),
            "names": [
                {"addr": hex(a), **info}
                for a, info in list(self.names.items())[:100]
            ],
        }
