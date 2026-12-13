"""
Source Mapper - يربط الـ source الحقيقي بالـ binary

عندما يكون لديك:
- PDB file
- Debug info
- RTTI info
- Symbol tables

يتم ربط الـ binary بأسماء حقيقية
"""
import re
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class SourceMapper:
    """Maps source symbols to binary addresses"""

    def __init__(self):
        self.symbols = {}  # name → addr
        self.addr_to_name = {}  # addr → name
        self.imports = {}  # addr → (module, name)
        self.exports = {}  # addr → name
        self.types = {}  # name → type info

    def load_pdb_symbols(self, symbols):
        """Load from PDB parser"""
        for sym in symbols:
            name = sym.get("name", "")
            addr = sym.get("addr", 0)
            if name and addr:
                self.symbols[name] = addr
                self.addr_to_name[addr] = name

    def load_from_demangler(self, mangled_map):
        """Load demangled names"""
        for mangled, addr in mangled_map.items():
            clean = mangled  # Would be demangled
            self.symbols[clean] = addr

    def load_from_rtti(self, classes):
        """Load from RTTI classes"""
        for c in classes:
            name = c.get("name", "")
            addr = c.get("addr", "")
            if name:
                try:
                    a = int(addr, 16) if isinstance(addr, str) else addr
                    self.symbols[name] = a
                    self.addr_to_name[a] = name
                except (ValueError, TypeError):
                    pass

    def resolve(self, addr):
        """Find the symbolic name for an address"""
        if addr in self.addr_to_name:
            return self.addr_to_name[addr]

        # Fuzzy: find nearest symbol
        if not self.symbols:
            return None

        best = None
        best_dist = float("inf")
        for name, sym_addr in self.symbols.items():
            dist = abs(sym_addr - addr)
            if dist < best_dist and dist < 0x10000:
                best = name
                best_dist = dist

        return best

    def get_module_for(self, addr):
        """Determine which module an address belongs to"""
        if addr in self.imports:
            return self.imports[addr]
        return None

    def enrich_function(self, func_info):
        """Enrich a function with its real name"""
        addr = func_info.get("addr")
        if isinstance(addr, str):
            try:
                addr = int(addr, 16)
            except ValueError:
                return func_info

        name = self.resolve(addr)
        if name:
            func_info["real_name"] = name
            func_info["name_source"] = "symbol"
        return func_info

    def enrich_report(self, report):
        """Enrich a full report"""
        for f in report.get("functions", []):
            self.enrich_function(f)
        return report

    def stats(self):
        return {
            "symbols": len(self.symbols),
            "imports": len(self.imports),
            "exports": len(self.exports),
        }
