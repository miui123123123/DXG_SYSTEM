"""
PDB Parser - Microsoft Program Database symbol reader
Reads public/private symbols from .pdb files
"""
import struct
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class PDBParser:
    """Read PDB files for symbol names"""

    PDB_MAGIC = b"Microsoft C/C++ MSF 7.00\r\n\x1aDS\0\0\0"

    def __init__(self, pdb_path):
        self.path = Path(pdb_path)
        self.data = b""
        self.symbols = []  # [(addr, name, type)]
        self.info = {}

    def load(self):
        if not self.path.exists():
            raise FileNotFoundError(self.path)
        self.data = self.path.read_bytes()
        return len(self.data)

    def is_valid(self):
        return self.data[:32] == self.PDB_MAGIC

    def parse(self):
        """Parse PDB header + streams"""
        if not self.is_valid():
            return {"error": "Not a valid PDB file"}

        # Parse MSF 7.0 header
        header = self._parse_msf_header()
        if "error" in header:
            return header

        # Find symbol stream (usually stream 1)
        symbol_records = self._extract_symbols()
        self.symbols = symbol_records

        return {
            "path": str(self.path),
            "size": len(self.data),
            "streams": header.get("num_streams", 0),
            "symbols_count": len(symbol_records),
        }

    def _parse_msf_header(self):
        try:
            offset = len(self.PDB_MAGIC) + 4  # skip magic + page_size
            # Page size (4 bytes)
            page_size = struct.unpack("<I", self.data[len(self.PDB_MAGIC):len(self.PDB_MAGIC)+4])[0]
            # Free page map
            # Number of pages
            # Directory size
            dir_size_offset = len(self.PDB_MAGIC) + 4 + 4 + 4
            directory_size = struct.unpack("<I", self.data[dir_size_offset:dir_size_offset+4])[0]
            return {
                "page_size": page_size,
                "directory_size": directory_size,
                "num_streams": directory_size // 4 if directory_size > 0 else 0,
            }
        except Exception as e:
            return {"error": str(e)}

    def _extract_symbols(self):
        """
        Extract symbol names from PDB.
        Note: Full PDB parsing requires a proper library.
        This is a lightweight heuristic scanner.
        """
        symbols = []
        # Scan for readable ASCII symbol-like strings
        data = self.data
        i = 0
        while i < len(data) - 8:
            # Public symbol record: 0x1108 type
            if data[i:i+2] == b"\x08\x11":
                # Public symbol: type(2) flags(2) offset(4) segment(2) name...
                try:
                    offset = struct.unpack("<I", data[i+4:i+8])[0]
                    seg = struct.unpack("<H", data[i+8:i+10])[0]
                    # Name is null-terminated string
                    name_start = i + 10
                    name_end = data.find(b"\x00", name_start)
                    if name_end > name_start and name_end - name_start < 256:
                        name = data[name_start:name_end].decode("ascii", "ignore")
                        if name and len(name) > 1:
                            symbols.append({
                                "addr": (seg << 4) + offset,
                                "name": name,
                                "type": "public",
                            })
                except Exception:
                    pass
            i += 1
        return symbols[:50000]

    def find_by_name(self, query):
        """Search symbols by name"""
        q = query.lower()
        return [s for s in self.symbols if q in s["name"].lower()]

    def find_by_address(self, addr):
        """Find symbols near an address"""
        return [s for s in self.symbols if abs(s["addr"] - addr) < 0x1000]

    def export_json(self):
        import json
        out = DXG_ROOT / "reports" / "pdb_symbols.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(self.symbols, indent=2), encoding="utf-8")
        return out

    def find_matching_pdb(self, exe_path):
        """Look for .pdb next to exe (by GUID ideally)"""
        exe = Path(exe_path)
        candidate = exe.with_suffix(".pdb")
        if candidate.exists():
            return candidate
        # Look for any .pdb in same folder
        for pdb in exe.parent.glob("*.pdb"):
            return pdb
        # Check Microsoft Symbol Server cache
        return None
