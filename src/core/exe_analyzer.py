"""
EXE Analyzer - Complete binary analysis
يستخرج كل شي من ملف exe
"""
import struct
import hashlib
import json
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class EXEAnalyzer:
    """Analyze PE/ELF binaries completely"""

    def __init__(self, exe_path):
        self.path = Path(exe_path)
        self.data = b""
        self.is_pe = False
        self.is_elf = False
        self.info = {}

    def load(self):
        if not self.path.exists():
            raise FileNotFoundError(self.path)
        self.data = self.path.read_bytes()
        self.is_pe = self.data[:2] == b"MZ"
        self.is_elf = self.data[:4] == b"\x7fELF"
        return len(self.data)

    def analyze(self):
        """Complete analysis"""
        info = {
            "path": str(self.path),
            "size": len(self.data),
            "sha256": hashlib.sha256(self.data).hexdigest(),
            "md5": hashlib.md5(self.data).hexdigest(),
            "type": "PE" if self.is_pe else ("ELF" if self.is_elf else "unknown"),
        }

        if self.is_pe:
            info.update(self._analyze_pe())
        elif self.is_elf:
            info.update(self._analyze_elf())

        info.update(self._extract_statistics())
        info.update(self._extract_strings())

        self.info = info
        return info

    def _analyze_pe(self):
        """PE-specific analysis"""
        try:
            import pefile
            pe = pefile.PE(str(self.path), fast_load=False)
            info = {
                "machine": hex(pe.FILE_HEADER.Machine),
                "timestamp": pe.FILE_HEADER.TimeDateStamp,
                "entry_point": hex(pe.OPTIONAL_HEADER.AddressOfEntryPoint + pe.OPTIONAL_HEADER.ImageBase),
                "image_base": hex(pe.OPTIONAL_HEADER.ImageBase),
                "subsystem": pe.OPTIONAL_HEADER.Subsystem,
                "dll_characteristics": hex(pe.OPTIONAL_HEADER.DllCharacteristics),
                "sections": [],
                "imports": [],
                "exports": [],
                "resources": [],
            }

            for sec in pe.sections:
                info["sections"].append({
                    "name": sec.Name.decode("utf-8", "ignore").rstrip("\x00"),
                    "va": hex(sec.VirtualAddress),
                    "vsize": sec.Misc_VirtualSize,
                    "rawsize": sec.SizeOfRawData,
                    "entropy": round(sec.get_entropy(), 3),
                    "characteristics": hex(sec.Characteristics),
                })

            if hasattr(pe, "DIRECTORY_ENTRY_IMPORT"):
                for imp in pe.DIRECTORY_ENTRY_IMPORT:
                    dll = imp.dll.decode("utf-8", "ignore")
                    funcs = []
                    for f in imp.imports:
                        if f.name:
                            funcs.append(f.name.decode("utf-8", "ignore"))
                    info["imports"].append({"dll": dll, "functions": funcs})

            if hasattr(pe, "DIRECTORY_ENTRY_EXPORT"):
                for e in pe.DIRECTORY_ENTRY_EXPORT.symbols:
                    info["exports"].append({
                        "name": e.name.decode() if e.name else f"ord{e.ordinal}",
                        "addr": hex(e.address),
                        "ordinal": e.ordinal,
                    })

            return info
        except Exception as e:
            return {"pe_error": str(e)}

    def _analyze_elf(self):
        """ELF-specific analysis"""
        info = {"bits": "64" if self.data[4] == 2 else "32"}
        try:
            info["entry"] = hex(struct.unpack("<Q" if info["bits"] == "64" else "<I",
                                             self.data[0x18:0x18 + (8 if info["bits"] == "64" else 4)])[0])
        except Exception:
            pass
        return info

    def _extract_statistics(self):
        """Overall statistics"""
        data = self.data
        stats = {
            "null_bytes": data.count(b"\x00"),
            "high_entropy_bytes": sum(1 for b in data if b > 200),
            "unique_bytes": len(set(data)),
            "total_bytes": len(data),
        }
        # Estimate entropy of whole file
        import math
        from collections import Counter
        c = Counter(data)
        n = len(data)
        if n > 0:
            stats["entropy"] = round(-sum((v / n) * math.log2(v / n) for v in c.values()), 3)
        return {"statistics": stats}

    def _extract_strings(self, min_len=5):
        """Extract ASCII + Unicode strings"""
        results = {"ascii_strings": [], "unicode_strings": []}
        # ASCII
        for m in re.finditer(rb"[\x20-\x7E]{%d,200}" % min_len, self.data):
            results["ascii_strings"].append({
                "offset": hex(m.start()),
                "string": m.group().decode("ascii", "ignore"),
            })
        # Unicode (UTF-16 LE)
        pattern = (rb"(?:[\x20-\x7E]\x00){%d,200}" % min_len)
        for m in re.finditer(pattern, self.data):
            try:
                s = m.group().decode("utf-16-le")
                results["unicode_strings"].append({
                    "offset": hex(m.start()),
                    "string": s,
                })
            except Exception:
                pass
        return results

    def save_report(self, name="exe_analysis.json"):
        out = DXG_ROOT / "reports" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(self.info, indent=2, default=str), encoding="utf-8")
        return out
