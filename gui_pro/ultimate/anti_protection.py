"""
Anti-Protection — Detect and analyze protections
"""
import math
from collections import Counter


class AntiProtection:
    """Detect and analyze game protections"""

    PROTECTION_SECTIONS = {
        ".vmp0": "VMProtect",
        ".vmp1": "VMProtect",
        ".vmp2": "VMProtect",
        ".themida": "Themida",
        ".winlice": "WinLicense",
        ".enigma1": "Enigma Protector",
        ".enigma2": "Enigma Protector",
        ".aspack": "ASPack",
        ".upx0": "UPX",
        ".upx1": "UPX",
        ".packed": "Generic Packer",
        ".petite": "Petite",
        ".mpress1": "MPRESS",
        ".mpress2": "MPRESS",
        ".nsp0": "NsPack",
        ".nsp1": "NsPack",
        ".yP": "Yoda Protector",
        ".pdata": "MSVC Exception Data",
    }

    ANTI_DEBUG_APIS = [
        "IsDebuggerPresent",
        "CheckRemoteDebuggerPresent",
        "NtQueryInformationProcess",
        "OutputDebugStringA",
        "OutputDebugStringW",
        "GetTickCount",
        "QueryPerformanceCounter",
        "NtSetInformationThread",
        "NtQueryObject",
        "NtClose",
    ]

    ANTI_VM_STRINGS = [
        b"vmware", b"virtualbox", b"vbox", b"qemu",
        b"xen", b"bochs", b"hyper-v", b"parallels",
        b"SbieDll", b"dbghelp", b"wine_get_unix_file_name",
    ]

    ANTI_DEBUG_STRINGS = [
        b"ollydbg", b"x64dbg", b"windbg", b"immunity",
        b"cheatengine", b"processhacker", b"Scylla",
        b"ida", b"ghidra",
    ]

    def __init__(self, scanner=None):
        self.scanner = scanner
        self.detections = []

    def detect_all(self):
        """Run all detections"""
        self.detections = []

        if not self.scanner:
            return self.detections

        # 1. Packer sections
        self._detect_packers()

        # 2. High entropy
        self._detect_packing_entropy()

        # 3. Anti-debug
        self._detect_anti_debug()

        # 4. Anti-VM
        self._detect_anti_vm()

        # 5. Anti-tools
        self._detect_anti_tools()

        return self.detections

    def _detect_packers(self):
        """Detect packer sections"""
        regions = self.scanner.list_regions()

        # Get loaded module paths
        paths = set()
        for r in regions:
            path = r.get("path", "").lower()
            if path:
                paths.add(path)

        # Check common packer section names in memory
        for r in regions:
            path = r.get("path", "")
            for section, packer in self.PROTECTION_SECTIONS.items():
                if section.lower() in path.lower():
                    self.detections.append({
                        "type": "packer",
                        "packer": packer,
                        "section": section,
                        "severity": "critical",
                        "reason": f"Found section: {section}",
                    })

    def _detect_packing_entropy(self):
        """Detect high entropy (packing)"""
        regions = self.scanner.list_regions()[:30]

        for r in regions:
            path = r.get("path", "").lower()
            # Only check code sections
            if "text" in path or "code" in path or "[anon]" in path:
                try:
                    data = self.scanner.read(r["start"], min(r["size"], 8192))
                    if data and len(data) >= 256:
                        ent = self._entropy(data)
                        if ent > 7.5:
                            self.detections.append({
                                "type": "high_entropy",
                                "addr": hex(r["start"]),
                                "entropy": round(ent, 2),
                                "severity": "high",
                                "reason": f"Entropy {ent:.2f} (possible encryption)",
                            })
                except Exception:
                    pass

    def _detect_anti_debug(self):
        """Detect anti-debug APIs in imports"""
        regions = self.scanner.list_regions()[:30]

        found = set()
        for r in regions:
            try:
                data = self.scanner.read(r["start"], min(r["size"], 1024 * 1024))
                if not data:
                    continue

                for api in self.ANTI_DEBUG_APIS:
                    if api.encode() in data:
                        found.add(api)

                # Check for other anti-debug patterns
                if b"rdtsc" in data:
                    found.add("rdtsc (timing check)")
                if b"\x0f\x31" in data:  # RDTSC opcode
                    found.add("RDTSC opcode")
                if b"\xcd\x03" in data:  # int3
                    found.add("int3 breakpoints")
                if b"\xcc" * 5 in data:
                    found.add("int3 breakpoints")

            except Exception:
                pass

        for api in found:
            self.detections.append({
                "type": "anti_debug",
                "name": api,
                "severity": "medium",
                "reason": f"Detected: {api}",
            })

    def _detect_anti_vm(self):
        """Detect anti-VM strings"""
        regions = self.scanner.list_regions()[:20]

        found = set()
        for r in regions:
            try:
                data = self.scanner.read(r["start"], min(r["size"], 1024 * 1024))
                if not data:
                    continue

                low = data.lower()
                for vm_str in self.ANTI_VM_STRINGS:
                    if vm_str.lower() in low:
                        found.add(vm_str.decode("ascii", "ignore"))
            except Exception:
                pass

        for name in found:
            self.detections.append({
                "type": "anti_vm",
                "name": name,
                "severity": "medium",
                "reason": f"Anti-VM string: {name}",
            })

    def _detect_anti_tools(self):
        """Detect anti-tool strings"""
        regions = self.scanner.list_regions()[:20]

        found = set()
        for r in regions:
            try:
                data = self.scanner.read(r["start"], min(r["size"], 1024 * 1024))
                if not data:
                    continue

                low = data.lower()
                for tool_str in self.ANTI_DEBUG_STRINGS:
                    if tool_str.lower() in low:
                        found.add(tool_str.decode("ascii", "ignore"))
            except Exception:
                pass

        for name in found:
            self.detections.append({
                "type": "anti_tool",
                "name": name,
                "severity": "high",
                "reason": f"Detects tool: {name}",
            })

    def _entropy(self, data):
        """Calculate entropy"""
        if not data:
            return 0
        c = Counter(data)
        n = len(data)
        return -sum((v/n) * math.log2(v/n) for v in c.values())

    def get_summary(self):
        """Summary by type"""
        summary = {}
        for d in self.detections:
            t = d.get("type", "unknown")
            summary[t] = summary.get(t, 0) + 1
        return summary

    def report(self):
        return {
            "total": len(self.detections),
            "summary": self.get_summary(),
            "detections": self.detections,
        }


if __name__ == "__main__":
    ap = AntiProtection()
    print(f"AntiProtection ready")
    print(f"Known packers: {len(AntiProtection.PROTECTION_SECTIONS)}")
    print(f"Anti-debug APIs: {len(AntiProtection.ANTI_DEBUG_APIS)}")
    print(f"Anti-VM strings: {len(AntiProtection.ANTI_VM_STRINGS)}")
