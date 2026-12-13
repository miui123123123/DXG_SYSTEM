"""Anti-Analysis Detector - Find anti-debug / anti-VM"""
import sys
from pathlib import Path

IS_WIN = sys.platform == "win32"


class AntiAnalysis:
    def __init__(self, pid, proc_name):
        self.pid = pid
        self.proc_name = proc_name
        self.findings = []

    def check_modules(self, modules):
        """Detect known anti-cheat / anti-debug modules"""
        KNOWN = {
            "battleye": ["BEClient", "BEService", "BEDaisy"],
            "easy_anti_cheat": ["EasyAntiCheat", "EasyAntiCheat_EOS"],
            "vanguard": ["vgc", "vgk"],
            "denuvo": ["Denuvo", "denuvo"],
            "vmprotect": ["VMP", "VMProtect"],
            "themida": ["Themida", "WinLicense"],
            "obsidium": ["Obsidium"],
            "safengine": ["Safengine"],
        }
        found = []
        for m in modules:
            name_lower = m.get("name", "").lower()
            for ac, patterns in KNOWN.items():
                for p in patterns:
                    if p.lower() in name_lower:
                        found.append({"anticheat": ac, "module": m.get("name")})
        self.findings.extend(found)
        return found

    def check_debug_flags(self):
        """Check if debugged flag is set"""
        if IS_WIN:
            try:
                import ctypes
                kernel32 = ctypes.WinDLL("kernel32")
                kernel32.IsDebuggerPresent.restype = ctypes.c_bool
                present = kernel32.IsDebuggerPresent()
                if present:
                    self.findings.append({"type": "debugger", "msg": "IsDebuggerPresent=True"})
            except Exception:
                pass
        return self.findings

    def report(self):
        return {"findings": self.findings, "count": len(self.findings)}
