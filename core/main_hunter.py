"""
Main Hunter - Locates main(), RTTL, and reconstructs source
المبتكر: يلقى نقطة البداية ويدخل في تحليل عميق
"""
import re
import struct
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class MainHunter:
    def __init__(self, scanner, proc_name, proc_exe=None):
        self.scanner = scanner
        self.proc_name = proc_name
        self.proc_exe = proc_exe
        self.main_addr = None
        self.main_bytes = b""
        self.rtti_tables = []
        self.vtables = []
        self.strings = []
        self.imports = []

    def hunt_elf_main(self):
        """ELF x86_64: _start -> __libc_start_main(main, ...)"""
        results = []
        # Find entry point
        entry = self._find_elf_entry()
        if entry:
            results.append({"stage": "entry", "addr": hex(entry)})

        # Scan for __libc_start_main pattern
        pattern = bytes.fromhex("488b05")  # mov rax, [rip+...]
        for region in self.scanner.list_regions():
            data = self.scanner.read(region["start"], min(region["size"], 65536))
            if len(data) < 16:
                continue
            # Look for the classic main load: mov rdi, <main>
            # 48 8d 3d XX XX XX XX  lea rdi, [rip+offset]
            for i in range(len(data) - 7):
                if data[i:i+3] == b"\x48\x8d\x3d":
                    offset = struct.unpack("<i", data[i+3:i+7])[0]
                    main_candidate = region["start"] + i + 7 + offset
                    results.append({
                        "stage": "main_candidate",
                        "caller": hex(region["start"] + i),
                        "main": hex(main_candidate),
                    })
                    if not self.main_addr:
                        self.main_addr = main_candidate
        return results

    def hunt_pe_main(self):
        """PE Windows: mainCRTStartup -> main(argc, argv, envp)"""
        results = []
        # Look for mainCRTStartup / WinMainCRTStartup
        # Pattern: 48 89 4C 24 08 (mov [rsp+8], rcx)
        # followed by setup
        for region in self.scanner.list_regions():
            data = self.scanner.read(region["start"], min(region["size"], 65536))
            for i in range(len(data) - 16):
                # call [rip+offset] pattern for __libc equivalent
                if data[i:i+2] == b"\xff\x15":
                    offset = struct.unpack("<i", data[i+2:i+6])[0]
                    target = region["start"] + i + 6 + offset
                    results.append({
                        "stage": "crt_call",
                        "caller": hex(region["start"] + i),
                        "target": hex(target),
                    })
        return results

    def _find_elf_entry(self):
        """Find entry from ELF header"""
        if self.proc_exe and Path(self.proc_exe).exists():
            try:
                with open(self.proc_exe, "rb") as f:
                    f.seek(0x18)  # e_entry
                    entry = struct.unpack("<Q", f.read(8))[0]
                    return entry
            except Exception:
                pass
        return None

    def read_main(self, size=4096):
        """Read main function bytes"""
        if not self.main_addr:
            return None
        self.main_bytes = self.scanner.read(self.main_addr, size)
        return self.main_bytes

    def extract_rodata_strings(self):
        """Extract strings from rodata section"""
        results = []
        for region in self.scanner.list_regions():
            if "rodata" not in region.get("path", "").lower():
                continue
            data = self.scanner.read(region["start"], min(region["size"], 1024 * 1024))
            # ASCII strings
            for m in re.finditer(rb"[\x20-\x7E]{4,128}", data):
                results.append({
                    "addr": hex(region["start"] + m.start()),
                    "string": m.group().decode("ascii", "ignore"),
                })
            # UTF-16 strings
            for m in re.finditer(rb"(?:[\x20-\x7E]\x00){4,128}", data):
                try:
                    s = m.group().decode("utf-16-le")
                    results.append({
                        "addr": hex(region["start"] + m.start()),
                        "string": s,
                        "encoding": "utf-16",
                    })
                except Exception:
                    pass
        self.strings = results[:5000]
        return self.strings

    def report(self):
        return {
            "main_addr": hex(self.main_addr) if self.main_addr else None,
            "main_size": len(self.main_bytes),
            "strings_found": len(self.strings),
            "rtti_tables": len(self.rtti_tables),
            "vtables": len(self.vtables),
        }
