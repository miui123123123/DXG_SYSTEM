"""
Suspicious Code Detector - Find weird/hidden code patterns
Detects: anti-debug, anti-VM, obfuscation, hidden data, shellcode, encryption
"""
import re
import struct
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class SuspiciousDetector:
    """Detect suspicious techniques"""

    # Anti-debug APIs
    ANTI_DEBUG = [
        "IsDebuggerPresent", "CheckRemoteDebuggerPresent",
        "NtQueryInformationProcess", "OutputDebugString",
        "GetTickCount", "QueryPerformanceCounter",
        "NtSetInformationThread", "SetUnhandledExceptionFilter",
        "DebugActiveProcess", "NtQueryObject",
    ]

    # Anti-VM strings
    ANTI_VM_STRINGS = [
        b"vmware", b"virtualbox", b"vbox", b"qemu",
        b"xen", b"bochs", b"hyper-v", b"parallels",
        b"VBOX", b"VMWARE", b"SbieDll", b"dbghelp",
        b"wine_get_unix_file_name",
    ]

    # Anti-debug strings
    ANTI_DEBUG_STRINGS = [
        b"ollydbg", b"x64dbg", b"ida", b"windbg",
        b"immunity", b"cheatengine", b"ProcessHacker",
        b"processhacker", b"Scylla",
    ]

    # Suspicious Windows APIs
    SUSPICIOUS_APIS = {
        "process_injection": [
            "CreateRemoteThread", "WriteProcessMemory", "VirtualAllocEx",
            "NtCreateThreadEx", "QueueUserAPC", "SetThreadContext",
        ],
        "code_injection": [
            "VirtualAlloc", "VirtualProtect", "LoadLibrary",
            "GetProcAddress", "CreateThread",
        ],
        "keylogging": [
            "SetWindowsHookEx", "GetAsyncKeyState", "GetKeyState",
            "GetKeyboardState",
        ],
        "screen_capture": [
            "BitBlt", "GetDC", "CreateCompatibleDC", "GetDIBits",
        ],
        "network_backdoor": [
            "WSAStartup", "socket", "connect", "bind", "listen",
            "accept", "send", "recv", "URLDownloadToFile",
        ],
        "persistence": [
            "RegSetValue", "RegCreateKey", "CreateService",
            "SchTasks", "StartupFolder",
        ],
        "crypto": [
            "CryptEncrypt", "CryptDecrypt", "CryptGenKey",
            "BCryptEncrypt", "BCryptDecrypt",
        ],
    }

    # Suspicious byte sequences
    BYTE_SIGNATURES = {
        "shellcode_like": b"\xfc\xe8",  # NOP + CALL
        "xor_decrypt_loop": b"\x30\xc0\x8a",  # XOR al,al
        "stack_pivot": b"\xc9\xc3",  # leave; ret
        "int3_breakpoint": b"\xcc",
        "anti_debug_int3": b"\xcd\x03",
    }

    def __init__(self, dxg_instance):
        self.dxg = dxg_instance
        self.findings = []

    def scan_all(self):
        """Run all suspicious checks"""
        self.findings = []
        self._scan_anti_debug()
        self._scan_anti_vm()
        self._scan_suspicious_apis()
        self._scan_strings()
        self._scan_byte_patterns()
        self._scan_entropy_anomalies()
        return self.report()

    def _scan_anti_debug(self):
        """Check for anti-debug techniques"""
        for s in getattr(self.dxg, "symbols", []):
            name = s.get("name", "")
            for api in self.ANTI_DEBUG:
                if api.lower() in name.lower():
                    self.findings.append({
                        "category": "anti_debug",
                        "severity": "medium",
                        "name": api,
                        "addr": s.get("addr"),
                        "description": f"Anti-debug API: {api}",
                    })

    def _scan_anti_vm(self):
        """Check for anti-VM strings"""
        if not self.dxg.scanner:
            return
        for region in self.dxg.scanner.list_regions(max_size=8*1024*1024)[:30]:
            data = self.dxg.scanner.read(region["start"], min(region["size"], 1024*1024))
            low = data.lower()
            for vm_str in self.ANTI_VM_STRINGS:
                if vm_str.lower() in low:
                    idx = low.find(vm_str.lower())
                    self.findings.append({
                        "category": "anti_vm",
                        "severity": "medium",
                        "name": vm_str.decode("ascii", "ignore"),
                        "addr": hex(region["start"] + idx),
                        "description": f"Anti-VM string: {vm_str.decode('ascii', 'ignore')}",
                    })

    def _scan_suspicious_apis(self):
        """Check imported APIs"""
        for s in getattr(self.dxg, "symbols", []):
            name = s.get("name", "")
            for category, apis in self.SUSPICIOUS_APIS.items():
                for api in apis:
                    if api.lower() in name.lower():
                        self.findings.append({
                            "category": category,
                            "severity": "high" if "injection" in category else "medium",
                            "name": api,
                            "addr": s.get("addr"),
                            "description": f"Suspicious API category '{category}': {api}",
                        })

    def _scan_strings(self):
        """Find anti-tool strings"""
        if not self.dxg.scanner:
            return
        for region in self.dxg.scanner.list_regions(max_size=8*1024*1024)[:30]:
            data = self.dxg.scanner.read(region["start"], min(region["size"], 1024*1024))
            low = data.lower()
            for s in self.ANTI_DEBUG_STRINGS:
                if s.lower() in low:
                    idx = low.find(s.lower())
                    self.findings.append({
                        "category": "anti_tool",
                        "severity": "high",
                        "name": s.decode("ascii", "ignore"),
                        "addr": hex(region["start"] + idx),
                        "description": f"Anti-tool string detected: {s.decode('ascii', 'ignore')}",
                    })

    def _scan_byte_patterns(self):
        """Scan for suspicious byte sequences"""
        if not self.dxg.scanner:
            return
        for region in self.dxg.scanner.list_regions(max_size=16*1024*1024)[:20]:
            if not region.get("perms", "").startswith("r-x") and "x" not in region.get("perms", ""):
                continue
            data = self.dxg.scanner.read(region["start"], min(region["size"], 2*1024*1024))
            for name, sig in self.BYTE_SIGNATURES.items():
                idx = 0
                while True:
                    idx = data.find(sig, idx)
                    if idx < 0:
                        break
                    self.findings.append({
                        "category": "byte_pattern",
                        "severity": "low",
                        "name": name,
                        "addr": hex(region["start"] + idx),
                        "description": f"Byte pattern: {name}",
                    })
                    idx += 1
                    if idx > 1000:
                        break

    def _scan_entropy_anomalies(self):
        """Look for high-entropy regions (encryption/packing)"""
        if not self.dxg.scanner:
            return
        import math
        from collections import Counter
        for region in self.dxg.scanner.list_regions(max_size=64*1024*1024)[:20]:
            data = self.dxg.scanner.read(region["start"], min(region["size"], 256*1024))
            if len(data) < 1024:
                continue
            c = Counter(data)
            n = len(data)
            ent = -sum((v/n)*math.log2(v/n) for v in c.values())
            if ent > 7.5:
                self.findings.append({
                    "category": "high_entropy",
                    "severity": "high",
                    "name": "high_entropy_region",
                    "addr": hex(region["start"]),
                    "description": f"High entropy region (possible encryption/packing): {ent:.2f}",
                    "entropy": round(ent, 2),
                    "size": len(data),
                })

    def report(self):
        from collections import Counter
        by_cat = Counter(f["category"] for f in self.findings)
        by_sev = Counter(f["severity"] for f in self.findings)
        return {
            "total": len(self.findings),
            "by_category": dict(by_cat),
            "by_severity": dict(by_sev),
            "findings": self.findings[:200],
        }

    def save(self):
        import json
        out = DXG_ROOT / "reports" / "suspicious.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(self.report(), indent=2, default=str), encoding="utf-8")
        return out
