"""
Deep Extractor - Extracts EVERYTHING from a running game
"""
import re
import json
import time
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class DeepExtractor:
    def __init__(self, scanner, pid, proc_name):
        self.scanner = scanner
        self.pid = pid
        self.proc_name = proc_name
        self.results = {}

    def extract_all(self, progress_cb=None):
        """Run all extraction tasks"""
        cb = progress_cb or (lambda m: print(m))

        cb("[DEEP] Starting extraction...")

        # 1. All strings
        cb("[DEEP] Extracting strings...")
        self.results["strings"] = self.extract_strings()

        # 2. All symbols
        cb("[DEEP] Extracting symbols...")
        self.results["symbols"] = self.extract_symbols()

        # 3. All modules
        cb("[DEEP] Enumerating modules...")
        self.results["modules"] = self.extract_modules()

        # 4. All threads
        cb("[DEEP] Enumerating threads...")
        self.results["threads"] = self.extract_threads()

        # 5. All handles (Windows)
        cb("[DEEP] Enumerating handles...")
        self.results["handles"] = self.extract_handles()

        # 6. Registry keys used (Windows)
        cb("[DEEP] Checking registry...")
        self.results["registry"] = self.extract_registry()

        # 7. Network connections
        cb("[DEEP] Checking network...")
        self.results["network"] = self.extract_network()

        # 8. Loaded DLLs
        cb("[DEEP] Enumerating DLLs...")
        self.results["dlls"] = self.extract_dlls()

        # 9. Memory regions summary
        cb("[DEEP] Analyzing regions...")
        self.results["regions"] = self.summarize_regions()

        # 10. Constants (magic numbers)
        cb("[DEEP] Finding constants...")
        self.results["constants"] = self.extract_constants()

        return self.results

    def extract_strings(self, min_len=6):
        """Extract all strings from memory"""
        strings = []
        for region in self.scanner.list_regions(max_size=16*1024*1024)[:50]:
            data = self.scanner.read(region["start"], min(region["size"], 4*1024*1024))
            if len(data) < 64:
                continue
            for m in re.finditer(rb"[\x20-\x7E]{%d,256}" % min_len, data):
                strings.append({
                    "addr": hex(region["start"] + m.start()),
                    "str": m.group().decode("ascii", "ignore"),
                    "region": region["path"],
                })
                if len(strings) > 50000:
                    break
        return strings[:50000]

    def extract_symbols(self):
        """Extract all symbols from loaded modules"""
        symbols = []
        try:
            import psutil
            proc = psutil.Process(self.pid)
            for m in proc.memory_maps():
                symbols.append({
                    "path": m.path,
                    "rss": m.rss,
                    "size": m.size,
                })
        except Exception:
            pass
        return symbols

    def extract_modules(self):
        """List all loaded modules"""
        modules = []
        try:
            import psutil
            proc = psutil.Process(self.pid)
            for m in proc.memory_maps():
                path = m.path
                if ".dll" in path.lower() or ".so" in path.lower():
                    modules.append({"path": path, "size": m.size})
        except Exception:
            pass
        return modules

    def extract_threads(self):
        """List all threads"""
        try:
            import psutil
            proc = psutil.Process(self.pid)
            return [{"id": t.id, "user_time": t.user_time, "sys_time": t.system_time}
                    for t in proc.threads()]
        except Exception:
            return []

    def extract_handles(self):
        """Windows handles (needs pywin32)"""
        try:
            import win32api
            import win32process
            import win32con
            handles = []
            # Not trivial, skip heavy lifting
            return handles
        except ImportError:
            return []

    def extract_registry(self):
        """Registry keys accessed (best-effort)"""
        try:
            import winreg
            keys = [
                (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE"),
                (winreg.HKEY_CURRENT_USER, r"SOFTWARE"),
            ]
            result = []
            for hive, subkey in keys:
                try:
                    with winreg.OpenKey(hive, subkey) as k:
                        result.append({"hive": "HKLM" if hive == winreg.HKEY_LOCAL_MACHINE else "HKCU", "key": subkey})
                except Exception:
                    pass
            return result
        except ImportError:
            return []

    def extract_network(self):
        """Active network connections"""
        try:
            import psutil
            conns = psutil.net_connections(kind="inet")
            return [{"laddr": str(c.laddr), "raddr": str(c.raddr), "status": c.status}
                    for c in conns if c.pid == self.pid]
        except Exception:
            return []

    def extract_dlls(self):
        """Loaded DLLs (Windows)"""
        try:
            import psutil
            proc = psutil.Process(self.pid)
            return [m.path for m in proc.memory_maps() if m.path.lower().endswith(".dll")]
        except Exception:
            return []

    def summarize_regions(self):
        """Summarize memory regions"""
        regions = self.scanner.list_regions()
        return {
            "total": len(regions),
            "total_size": sum(r["size"] for r in regions),
            "readable": sum(1 for r in regions if "r" in r["perms"]),
            "writable": sum(1 for r in regions if "w" in r["perms"]),
            "executable": sum(1 for r in regions if "x" in r["perms"]),
        }

    def extract_constants(self):
        """Find magic numbers and constants"""
        MAGIC = {
            b"\x89PNG": "PNG image",
            b"JFIF": "JPEG image",
            b"PK\x03\x04": "ZIP archive",
            b"Rar!": "RAR archive",
            b"\x7fELF": "ELF binary",
            b"MZ": "PE binary",
        }
        results = []
        for region in self.scanner.list_regions()[:20]:
            data = self.scanner.read(region["start"], min(region["size"], 1024*1024))
            for magic, desc in MAGIC.items():
                idx = data.find(magic)
                if idx >= 0:
                    results.append({
                        "magic": magic.hex(),
                        "desc": desc,
                        "addr": hex(region["start"] + idx),
                    })
        return results

    def save(self, output_name="deep_extraction.json"):
        out = DXG_ROOT / "reports" / output_name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(self.results, indent=2, default=str), encoding="utf-8")
        return out
