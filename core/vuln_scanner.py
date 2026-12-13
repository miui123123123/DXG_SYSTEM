"""
Vulnerability Scanner - Finds security bugs
Detects: buffer overflow, format string, UAF, double-free, integer overflow, race conditions
"""
import re
import struct
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class VulnerabilityScanner:
    """Scan for common vulnerability patterns"""

    # Dangerous API pairs
    DANGEROUS_APIS = {
        "buffer_overflow": [
            "strcpy", "strcat", "sprintf", "gets", "scanf",
            "wcscpy", "wcscat", "vsprintf",
            "lstrcpy", "lstrcat",
        ],
        "format_string": [
            "printf", "fprintf", "sprintf", "snprintf",
            "syslog", "vprintf",
        ],
        "integer_overflow": [
            "malloc", "calloc", "realloc", "new",
        ],
        "use_after_free": [
            "free", "delete", "HeapFree",
        ],
        "double_free": [
            "free", "delete", "HeapFree",
        ],
        "race_condition": [
            "CreateFile", "CreateProcess", "system",
        ],
    }

    # Safe counterparts
    SAFE_ALTERNATIVES = {
        "strcpy": "strncpy_s / strcpy_s",
        "strcat": "strncat_s / strcat_s",
        "sprintf": "snprintf / sprintf_s",
        "gets": "fgets / gets_s",
        "scanf": "scanf_s",
        "malloc": "checked_malloc / calloc",
        "free": "free_s / unique_ptr",
    }

    # Common bug patterns in disassembly
    ASM_PATTERNS = {
        "unchecked_loop": r"loop\s+0x[0-9a-f]+",
        "signedness": r"(cmp|test).*j[sla]",
        "potential_null_deref": r"mov\s+\[r[a-z]+\],\s*r[a-z]+",
        "integer_truncation": r"mov\s+e[a-z]+,\s*r[a-z]+",
        "stack_overflow_check_missing": r"sub\s+rsp,\s*0x[0-9a-f]{3,}",
    }

    def __init__(self, dxg_instance):
        self.dxg = dxg_instance
        self.findings = []

    def scan_all(self):
        """Run all vulnerability checks"""
        self.findings = []

        self._scan_imports()
        self._scan_function_names()
        self._scan_assembly_patterns()
        self._scan_strings()

        return self.report()

    def _scan_imports(self):
        """Check imported functions for dangerous ones"""
        symbols = getattr(self.dxg, "symbols", [])
        for s in symbols:
            name = s.get("name", "").lower()
            for vuln_type, apis in self.DANGEROUS_APIS.items():
                for api in apis:
                    if api.lower() in name:
                        self.findings.append({
                            "type": vuln_type,
                            "severity": self._severity(vuln_type),
                            "api": api,
                            "addr": s.get("addr"),
                            "description": f"Dangerous API detected: {api}",
                            "recommendation": f"Use {self.SAFE_ALTERNATIVES.get(api, 'safe alternative')}",
                            "cwe": self._cwe(vuln_type),
                        })

    def _scan_function_names(self):
        """Heuristic: names containing risky keywords"""
        keywords = {
            "parse": "input_parsing",
            "process": "data_processing",
            "copy": "memory_copy",
            "alloc": "allocation",
            "free": "deallocation",
            "net": "network_input",
            "recv": "network_input",
            "read": "input_read",
            "user": "user_input",
        }

        for s in getattr(self.dxg, "symbols", []):
            name = s.get("name", "").lower()
            for kw, vuln_type in keywords.items():
                if kw in name and any(x in name for x in ["", "user", "input", "recv"]):
                    # Only flag if it looks input-related
                    if "user" in name or "input" in name or "recv" in name:
                        self.findings.append({
                            "type": "input_handling",
                            "severity": "low",
                            "function": s.get("name"),
                            "addr": s.get("addr"),
                            "description": f"Function handles input: {s.get('name')}",
                            "recommendation": "Audit for proper bounds checking",
                        })

    def _scan_assembly_patterns(self):
        """Scan disassembled code for risky patterns"""
        if not self.dxg.scanner or not self.dxg.dis:
            return

        # Sample some functions from symbols
        symbols = getattr(self.dxg, "symbols", [])[:100]
        for s in symbols:
            addr = s.get("addr")
            if not addr:
                continue
            try:
                a = int(addr, 16) if isinstance(addr, str) else addr
                if a == 0:
                    continue
                code = self.dxg.scanner.read(a, 512)
                if not code:
                    continue

                asm = self.dxg.dis.disasm(code, a, 100)
                asm_text = "\n".join(asm)

                for pattern_name, pattern in self.ASM_PATTERNS.items():
                    if re.search(pattern, asm_text):
                        self.findings.append({
                            "type": pattern_name,
                            "severity": "medium",
                            "function": s.get("name"),
                            "addr": addr,
                            "description": f"Pattern '{pattern_name}' in {s.get('name')}",
                            "recommendation": "Manual review required",
                        })
            except Exception:
                pass

    def _scan_strings(self):
        """Find format strings and suspicious strings"""
        if not self.dxg.scanner:
            return

        # Format string specifiers
        format_patterns = [b"%s", b"%n", b"%x", b"%d"]

        for region in self.dxg.scanner.list_regions(max_size=8*1024*1024)[:20]:
            data = self.dxg.scanner.read(region["start"], min(region["size"], 1024*1024))
            for pat in format_patterns:
                idx = 0
                while True:
                    idx = data.find(pat, idx)
                    if idx < 0:
                        break
                    # Check if it's a user-controlled format
                    context = data[max(0, idx-20):idx+len(pat)+20]
                    self.findings.append({
                        "type": "potential_format_string",
                        "severity": "medium",
                        "addr": hex(region["start"] + idx),
                        "description": f"Format string found: {pat.decode()}",
                        "context": context.decode("ascii", "ignore"),
                        "recommendation": "Check if user-controlled",
                    })
                    idx += 1

    def _severity(self, vuln_type):
        return {
            "buffer_overflow": "critical",
            "format_string": "high",
            "integer_overflow": "high",
            "use_after_free": "critical",
            "double_free": "critical",
            "race_condition": "medium",
        }.get(vuln_type, "info")

    def _cwe(self, vuln_type):
        return {
            "buffer_overflow": "CWE-120",
            "format_string": "CWE-134",
            "integer_overflow": "CWE-190",
            "use_after_free": "CWE-416",
            "double_free": "CWE-415",
            "race_condition": "CWE-362",
        }.get(vuln_type, "CWE-Unknown")

    def report(self):
        from collections import Counter
        by_type = Counter(f["type"] for f in self.findings)
        by_sev = Counter(f["severity"] for f in self.findings)
        return {
            "total_findings": len(self.findings),
            "by_type": dict(by_type),
            "by_severity": dict(by_sev),
            "findings": sorted(self.findings,
                                key=lambda x: {"critical": 0, "high": 1, "medium": 2, "low": 3}.get(x["severity"], 4))[:200],
        }

    def save(self):
        import json
        out = DXG_ROOT / "reports" / "vulnerabilities.json"
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(self.report(), indent=2, default=str), encoding="utf-8")
        return out
