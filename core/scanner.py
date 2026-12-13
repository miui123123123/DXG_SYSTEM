"""Memory Scanner - Windows & Linux"""
import ctypes
import re
import sys
from ctypes import wintypes

IS_WIN = sys.platform == "win32"

if IS_WIN:
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    PROCESS_VM_READ = 0x0010
    PROCESS_QUERY_INFORMATION = 0x0400
    MEM_COMMIT = 0x1000
    PAGE_READABLE = (0x02, 0x04, 0x20, 0x40)


class MemoryScanner:
    def __init__(self, pid):
        self.pid = pid
        self.maps = []
        self.handle = None
        self.mem_file = None
        self._backend = "win" if IS_WIN else "linux"

    def open(self):
        if IS_WIN:
            self.handle = kernel32.OpenProcess(
                PROCESS_VM_READ | PROCESS_QUERY_INFORMATION, False, self.pid
            )
            if not self.handle:
                raise PermissionError(
                    f"OpenProcess failed (err={ctypes.get_last_error()}). Run as Admin."
                )
            self._enum_win()
        else:
            self.mem_file = open(f"/proc/{self.pid}/mem", "rb", buffering=0)
            self._enum_linux()
        return True

    def _enum_win(self):
        class MBI(ctypes.Structure):
            _fields_ = [
                ("BaseAddress", ctypes.c_void_p),
                ("AllocationBase", ctypes.c_void_p),
                ("AllocationProtect", wintypes.DWORD),
                ("RegionSize", ctypes.c_size_t),
                ("State", wintypes.DWORD),
                ("Protect", wintypes.DWORD),
                ("Type", wintypes.DWORD),
            ]
        mbi = MBI()
        addr = 0
        max_addr = 0x7FFFFFFFFFFF
        while addr < max_addr:
            r = kernel32.VirtualQueryEx(
                self.handle, ctypes.c_void_p(addr),
                ctypes.byref(mbi), ctypes.sizeof(mbi)
            )
            if not r:
                break
            if mbi.State == MEM_COMMIT and mbi.Protect in PAGE_READABLE:
                self.maps.append({
                    "start": mbi.BaseAddress,
                    "end": mbi.BaseAddress + mbi.RegionSize,
                    "size": mbi.RegionSize,
                    "perms": "r",
                    "path": "[win]",
                })
            addr = mbi.BaseAddress + mbi.RegionSize

    def _enum_linux(self):
        with open(f"/proc/{self.pid}/maps") as f:
            for line in f:
                m = re.match(
                    r"([0-9a-f]+)-([0-9a-f]+)\s+(\S+)\s+\S+\s+\S+\s+\S+\s*(.*)", line
                )
                if not m:
                    continue
                start, end, perms, path = m.groups()
                if "r" not in perms:
                    continue
                self.maps.append({
                    "start": int(start, 16),
                    "end": int(end, 16),
                    "size": int(end, 16) - int(start, 16),
                    "perms": perms,
                    "path": path.strip() or "[anon]",
                })

    def list_regions(self, min_size=0x1000, max_size=256 * 1024 * 1024):
        return [m for m in self.maps if min_size < m["size"] < max_size]

    def read(self, addr, size):
        if IS_WIN:
            buf = ctypes.create_string_buffer(size)
            read = ctypes.c_size_t(0)
            ok = kernel32.ReadProcessMemory(
                self.handle, ctypes.c_void_p(addr),
                buf, size, ctypes.byref(read)
            )
            return buf.raw[:read.value] if ok else b""
        else:
            try:
                self.mem_file.seek(addr)
                return self.mem_file.read(size)
            except Exception:
                return b""

    def close(self):
        if IS_WIN and self.handle:
            kernel32.CloseHandle(self.handle)
        elif self.mem_file:
            self.mem_file.close()
