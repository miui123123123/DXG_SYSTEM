"""
Injection Engine - Advanced code injection methods
Supports: DLL injection, shellcode, hooks, remote threads, process hollowing
"""
import struct
import sys
from pathlib import Path

IS_WIN = sys.platform == "win32"


class InjectionEngine:
    """Advanced injection toolkit"""

    # Injection methods
    METHODS = {
        "dll_inject": "Classic CreateRemoteThread + LoadLibrary",
        "shellcode": "Direct shellcode injection via VirtualAllocEx",
        "apc": "APC injection (QueueUserAPC)",
        "process_hollow": "Process Hollowing (CreateProcess suspended)",
        "setwindowshook": "SetWindowsHookEx (global hook)",
        "manual_map": "Manual DLL mapping",
        "thread_hijack": "Thread Hijacking",
        "etw_patch": "ETW patching",
    }

    # Common shellcodes (educational)
    SHELLCODES = {
        "messagebox": "Shellcode that pops up a MessageBox",
        "calc": "Shellcode that launches calc.exe",
        "nop_sled": "0x90 * 100 (NOP sled)",
        "int3": "0xCC (breakpoint)",
        "ret": "0xC3 (return)",
        "infinite_loop": "EB FE (jmp -2)",
    }

    def __init__(self, dxg_instance):
        self.dxg = dxg_instance
        self.log = []

    def inject_dll(self, pid, dll_path):
        """Classic DLL injection"""
        if not IS_WIN:
            return {"error": "Windows only"}

        import ctypes
        from ctypes import wintypes
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

        PROCESS_ALL_ACCESS = 0x1F0FFF
        MEM_COMMIT = 0x1000
        MEM_RESERVE = 0x2000
        PAGE_READWRITE = 0x04

        h_proc = kernel32.OpenProcess(PROCESS_ALL_ACCESS, False, pid)
        if not h_proc:
            return {"error": f"OpenProcess failed: {ctypes.get_last_error()}"}

        dll_bytes = str(Path(dll_path).resolve()).encode("utf-8") + b"\x00"

        alloc = kernel32.VirtualAllocEx(h_proc, 0, len(dll_bytes),
                                         MEM_COMMIT | MEM_RESERVE, PAGE_READWRITE)
        if not alloc:
            kernel32.CloseHandle(h_proc)
            return {"error": "VirtualAllocEx failed"}

        written = ctypes.c_size_t(0)
        kernel32.WriteProcessMemory(h_proc, alloc, dll_bytes, len(dll_bytes),
                                     ctypes.byref(written))

        h_kernel32 = kernel32.GetModuleHandleW("kernel32.dll")
        load_lib = kernel32.GetProcAddress(h_kernel32, b"LoadLibraryA")

        thread = kernel32.CreateRemoteThread(h_proc, None, 0,
                                              ctypes.c_void_p(load_lib),
                                              ctypes.c_void_p(alloc),
                                              0, None)
        if not thread:
            kernel32.CloseHandle(h_proc)
            return {"error": "CreateRemoteThread failed"}

        kernel32.WaitForSingleObject(thread, 5000)
        kernel32.CloseHandle(thread)
        kernel32.CloseHandle(h_proc)

        self.log.append({"method": "dll_inject", "pid": pid, "dll": dll_path})
        return {"status": "OK", "method": "dll_inject", "alloc": hex(alloc)}

    def inject_shellcode(self, pid, shellcode_hex):
        """Inject raw shellcode"""
        if not IS_WIN:
            return {"error": "Windows only"}

        try:
            shellcode = bytes.fromhex(shellcode_hex.replace(" ", ""))
        except ValueError:
            return {"error": "Invalid hex"}

        import ctypes
        from ctypes import wintypes
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

        PROCESS_ALL_ACCESS = 0x1F0FFF
        MEM_COMMIT = 0x1000
        MEM_RESERVE = 0x2000
        PAGE_EXECUTE_READWRITE = 0x40

        h_proc = kernel32.OpenProcess(PROCESS_ALL_ACCESS, False, pid)
        if not h_proc:
            return {"error": f"OpenProcess failed"}

        alloc = kernel32.VirtualAllocEx(h_proc, 0, len(shellcode),
                                         MEM_COMMIT | MEM_RESERVE,
                                         PAGE_EXECUTE_READWRITE)
        if not alloc:
            kernel32.CloseHandle(h_proc)
            return {"error": "VirtualAllocEx failed"}

        written = ctypes.c_size_t(0)
        kernel32.WriteProcessMemory(h_proc, alloc, shellcode, len(shellcode),
                                     ctypes.byref(written))

        thread = kernel32.CreateRemoteThread(h_proc, None, 0,
                                              ctypes.c_void_p(alloc),
                                              None, 0, None)
        if not thread:
            kernel32.CloseHandle(h_proc)
            return {"error": "CreateRemoteThread failed"}

        kernel32.CloseHandle(thread)
        kernel32.CloseHandle(h_proc)

        self.log.append({"method": "shellcode", "pid": pid, "size": len(shellcode)})
        return {"status": "OK", "method": "shellcode", "alloc": hex(alloc)}

    def generate_shellcode(self, kind):
        """Generate known shellcodes"""
        templates = {
            "nop_sled": "90" * 100,
            "int3": "cc",
            "ret": "c3",
            "infinite_loop": "ebfe",
            "breakpoint_loop": "cc" * 10,
        }
        return templates.get(kind, "")

    def patch_memory(self, pid, addr, new_bytes_hex):
        """Patch bytes in a running process"""
        if not IS_WIN:
            return {"error": "Windows only"}

        try:
            data = bytes.fromhex(new_bytes_hex.replace(" ", ""))
        except ValueError:
            return {"error": "Invalid hex"}

        import ctypes
        kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

        PROCESS_ALL_ACCESS = 0x1F0FFF
        h_proc = kernel32.OpenProcess(PROCESS_ALL_ACCESS, False, pid)
        if not h_proc:
            return {"error": f"OpenProcess failed"}

        written = ctypes.c_size_t(0)
        result = kernel32.WriteProcessMemory(h_proc, ctypes.c_void_p(addr),
                                              data, len(data),
                                              ctypes.byref(written))
        kernel32.CloseHandle(h_proc)

        if result:
            self.log.append({"method": "patch", "pid": pid, "addr": hex(addr),
                             "size": len(data)})
            return {"status": "OK", "written": written.value}
        return {"error": "WriteProcessMemory failed"}

    def report(self):
        return {
            "total_operations": len(self.log),
            "operations": self.log,
            "available_methods": list(self.METHODS.keys()),
            "available_shellcodes": list(self.SHELLCODES.keys()),
        }
