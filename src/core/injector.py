"""DLL Injector - Classic CreateRemoteThread injection"""
import sys
from pathlib import Path

IS_WIN = sys.platform == "win32"

if IS_WIN:
    import ctypes
    from ctypes import wintypes
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    PROCESS_ALL_ACCESS = 0x1F0FFF
    MEM_COMMIT = 0x1000
    MEM_RESERVE = 0x2000
    PAGE_READWRITE = 0x04


class Injector:
    def __init__(self, pid):
        self.pid = pid
        self.handle = None

    def open(self):
        if not IS_WIN:
            raise RuntimeError("Injector only works on Windows")
        self.handle = kernel32.OpenProcess(PROCESS_ALL_ACCESS, False, self.pid)
        if not self.handle:
            raise PermissionError(
                f"OpenProcess failed: {ctypes.get_last_error()}. Run as Admin."
            )
        return True

    def inject_dll(self, dll_path):
        dll_path = str(Path(dll_path).resolve())
        if not Path(dll_path).exists():
            raise FileNotFoundError(dll_path)

        dll_bytes = dll_path.encode("utf-8") + b"\x00"
        size = len(dll_bytes)

        alloc = kernel32.VirtualAllocEx(
            self.handle, 0, size, MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE
        )
        if not alloc:
            raise RuntimeError("VirtualAllocEx failed")

        written = ctypes.c_size_t(0)
        kernel32.WriteProcessMemory(
            self.handle, ctypes.c_void_p(alloc),
            dll_bytes, size, ctypes.byref(written)
        )

        h_kernel32 = kernel32.GetModuleHandleW("kernel32.dll")
        load_lib = kernel32.GetProcAddress(h_kernel32, b"LoadLibraryA")

        thread = kernel32.CreateRemoteThread(
            self.handle, None, 0,
            ctypes.c_void_p(load_lib),
            ctypes.c_void_p(alloc),
            0, None
        )
        if not thread:
            raise RuntimeError("CreateRemoteThread failed")

        kernel32.WaitForSingleObject(thread, 5000)
        kernel32.CloseHandle(thread)

        return {"alloc": hex(alloc), "dll": dll_path}

    def close(self):
        if self.handle:
            kernel32.CloseHandle(self.handle)
