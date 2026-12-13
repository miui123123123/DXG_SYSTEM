"""Symbol Extractor - Windows PE & Linux ELF"""
import re
import sys
from pathlib import Path

IS_WIN = sys.platform == "win32"


class Symbolizer:
    def from_process(self, pid):
        return self._win(pid) if IS_WIN else self._linux(pid)

    def _win(self, pid):
        syms = []
        try:
            import psutil
            import pefile
            proc = psutil.Process(pid)
            exe = proc.exe()
            if exe and Path(exe).exists():
                pe = pefile.PE(exe, fast_load=True)
                if hasattr(pe, "DIRECTORY_ENTRY_EXPORT"):
                    for e in pe.DIRECTORY_ENTRY_EXPORT.symbols:
                        syms.append({
                            "name": e.name.decode() if e.name else f"ord{e.ordinal}",
                            "addr": e.address,
                            "type": "export",
                        })
        except Exception as ex:
            syms.append({"error": str(ex)})
        return syms

    def _linux(self, pid):
        syms = []
        try:
            with open(f"/proc/{pid}/maps") as f:
                for line in f:
                    m = re.search(r"([0-9a-f]+)-([0-9a-f]+).*?(\S+\.so.*)", line)
                    if m:
                        syms.append({
                            "addr": int(m.group(1), 16),
                            "name": m.group(3).strip(),
                            "type": "lib",
                        })
        except Exception:
            pass
        return syms
