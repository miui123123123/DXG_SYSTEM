"""
Patch Editor - OllyDbg/x64dbg style memory patching
"""
from datetime import datetime
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class PatchEditor:
    def __init__(self, scanner):
        self.scanner = scanner
        self.patches = []  # history

    def patch_bytes(self, addr, new_bytes, comment=""):
        """Write bytes to memory (needs w permission)"""
        original = self.scanner.read(addr, len(new_bytes))
        success = self._write(addr, new_bytes)
        entry = {
            "ts": datetime.now().isoformat(),
            "addr": hex(addr),
            "original": original.hex(),
            "patched": new_bytes.hex(),
            "comment": comment,
            "success": success,
        }
        self.patches.append(entry)
        return entry

    def _write(self, addr, data):
        """Write memory (Windows/Linux)"""
        import sys
        if sys.platform == "win32":
            import ctypes
            from ctypes import wintypes
            kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
            PROCESS_VM_WRITE = 0x0020
            PROCESS_VM_OPERATION = 0x0008
            h = kernel32.OpenProcess(PROCESS_VM_WRITE | PROCESS_VM_OPERATION, False, self.scanner.pid)
            if not h:
                return False
            written = ctypes.c_size_t(0)
            result = kernel32.WriteProcessMemory(
                h, ctypes.c_void_p(addr), data, len(data), ctypes.byref(written)
            )
            kernel32.CloseHandle(h)
            return bool(result)
        else:
            try:
                with open(f"/proc/{self.scanner.pid}/mem", "r+b") as f:
                    f.seek(addr)
                    f.write(data)
                return True
            except Exception:
                return False

    def patch_nops(self, addr, length):
        """Replace with NOPs"""
        return self.patch_bytes(addr, b"\x90" * length, "NOP patch")

    def patch_jump(self, addr, target):
        """Replace with jump to target (x86_64: E9 rel32)"""
        import struct
        rel = target - (addr + 5)
        data = b"\xe9" + struct.pack("<i", rel)
        return self.patch_bytes(addr, data, f"JMP to {hex(target)}")

    def restore(self, addr, original_hex):
        """Restore original bytes"""
        return self.patch_bytes(addr, bytes.fromhex(original_hex), "RESTORE")

    def save_history(self, name="patches.json"):
        out = DXG_ROOT / "reports" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(self.patches, indent=2), encoding="utf-8")
        return out

    def report(self):
        return {
            "total_patches": len(self.patches),
            "successful": sum(1 for p in self.patches if p["success"]),
            "history": self.patches,
        }
