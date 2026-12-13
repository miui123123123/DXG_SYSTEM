"""
Kernel Reader - Read process memory even with protections
Uses multiple techniques to bypass read restrictions
"""
import sys
import ctypes
import time

IS_WIN = sys.platform == "win32"

if IS_WIN:
    from ctypes import wintypes
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    ntdll = ctypes.WinDLL("ntdll")


class KernelReader:
    """Read kernel-protected memory"""

    def __init__(self, pid):
        self.pid = pid
        self.techniques_used = []
        self.handle = None

    def open_with_full_access(self):
        """Open with maximum privileges"""
        if not IS_WIN:
            return False

        # Try full access first
        handle = kernel32.OpenProcess(0x1F0FFF, False, self.pid)
        if handle:
            self.handle = handle
            self.techniques_used.append("PROCESS_ALL_ACCESS")
            return True

        # Fallback: try query + read
        for access in [0x0410, 0x0010, 0x0400]:
            handle = kernel32.OpenProcess(access, False, self.pid)
            if handle:
                self.handle = handle
                self.techniques_used.append(f"access_0x{access:x}")
                return True

        return False

    def enable_debug_privilege(self):
        """Enable SeDebugPrivilege"""
        if not IS_WIN:
            return False

        try:
            advapi32 = ctypes.WinDLL("advapi32")
            kernel32_local = ctypes.WinDLL("kernel32")

            # Get current process token
            token = wintypes.HANDLE()
            advapi32.OpenProcessToken(
                kernel32_local.GetCurrentProcess(),
                0x0020 | 0x0008,  # TOKEN_ADJUST_PRIVILEGES | TOKEN_QUERY
                ctypes.byref(token)
            )

            # Lookup privilege
            class LUID(ctypes.Structure):
                _fields_ = [("LowPart", wintypes.DWORD), ("HighPart", wintypes.LONG)]

            class LUID_AND_ATTRIBUTES(ctypes.Structure):
                _fields_ = [("Luid", LUID), ("Attributes", wintypes.DWORD)]

            class TOKEN_PRIVILEGES(ctypes.Structure):
                _fields_ = [
                    ("PrivilegeCount", wintypes.DWORD),
                    ("Privileges", LUID_AND_ATTRIBUTES * 1),
                ]

            luid = LUID()
            advapi32.LookupPrivilegeValueW(None, "SeDebugPrivilege", ctypes.byref(luid))

            tp = TOKEN_PRIVILEGES()
            tp.PrivilegeCount = 1
            tp.Privileges[0].Luid = luid
            tp.Privileges[0].Attributes = 0x00000002  # SE_PRIVILEGE_ENABLED

            advapi32.AdjustTokenPrivileges(
                token, False, ctypes.byref(tp), 0, None, None
            )
            kernel32_local.CloseHandle(token)

            self.techniques_used.append("SeDebugPrivilege")
            return True
        except Exception:
            return False

    def read_via_ntreadvirtualmemory(self, addr, size):
        """Read using NtReadVirtualMemory (less detected)"""
        if not IS_WIN or not self.handle:
            return b""

        buf = ctypes.create_string_buffer(size)
        bytes_read = ctypes.c_size_t(0)

        status = ntdll.NtReadVirtualMemory(
            self.handle,
            ctypes.c_void_p(addr),
            buf,
            size,
            ctypes.byref(bytes_read)
        )

        if status == 0:  # STATUS_SUCCESS
            self.techniques_used.append("NtReadVirtualMemory")
            return buf.raw[:bytes_read.value]
        return b""

    def read_via_readprocessmemory(self, addr, size):
        """Read using ReadProcessMemory"""
        if not IS_WIN or not self.handle:
            return b""

        buf = ctypes.create_string_buffer(size)
        bytes_read = ctypes.c_size_t(0)

        ok = kernel32.ReadProcessMemory(
            self.handle,
            ctypes.c_void_p(addr),
            buf,
            size,
            ctypes.byref(bytes_read)
        )

        if ok:
            self.techniques_used.append("ReadProcessMemory")
            return buf.raw[:bytes_read.value]
        return b""

    def read(self, addr, size):
        """Try multiple techniques"""
        # Try NtReadVirtualMemory first (stealthier)
        data = self.read_via_ntreadvirtualmemory(addr, size)
        if data:
            return data

        # Fallback to ReadProcessMemory
        data = self.read_via_readprocessmemory(addr, size)
        if data:
            return data

        return b""

    def close(self):
        if self.handle:
            kernel32.CloseHandle(self.handle)
            self.handle = None

    def report(self):
        return {
            "pid": self.pid,
            "handle_open": self.handle is not None,
            "techniques": list(set(self.techniques_used)),
        }
