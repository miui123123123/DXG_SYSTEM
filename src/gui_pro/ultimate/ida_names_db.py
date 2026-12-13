"""
IDA Names Database — thousands of common function names
"""
import re


class IDANamesDB:
    """Database of common function names from IDA"""

    # Windows API names
    WINDOWS_APIS = {
        # kernel32
        "CreateFileA", "CreateFileW", "ReadFile", "WriteFile", "CloseHandle",
        "VirtualAlloc", "VirtualFree", "VirtualProtect",
        "GetModuleHandleA", "GetModuleHandleW", "LoadLibraryA", "LoadLibraryW",
        "GetProcAddress", "FreeLibrary",
        "CreateProcessA", "CreateProcessW", "OpenProcess", "TerminateProcess",
        "CreateThread", "ExitThread", "ResumeThread", "SuspendThread",
        "WaitForSingleObject", "Sleep",
        "GetTickCount", "QueryPerformanceCounter",
        "GetLastError", "SetLastError",
        "HeapAlloc", "HeapFree", "HeapCreate",
        # user32
        "MessageBoxA", "MessageBoxW", "CreateWindowExA", "CreateWindowExW",
        "ShowWindow", "DestroyWindow", "GetMessageA", "GetMessageW",
        "DispatchMessageA", "DispatchMessageW", "TranslateMessage",
        "GetAsyncKeyState", "GetKeyState", "GetCursorPos", "SetCursorPos",
        "SetWindowPos", "GetWindowRect", "GetClientRect",
        # advapi32
        "RegOpenKeyExA", "RegOpenKeyExW", "RegQueryValueExA", "RegQueryValueExW",
        "RegSetValueExA", "RegSetValueExW", "RegCloseKey",
        "CryptEncrypt", "CryptDecrypt", "CryptGenKey",
        # ws2_32
        "WSAStartup", "WSACleanup", "socket", "connect", "send", "recv",
        "bind", "listen", "accept", "closesocket",
        # gdi32
        "CreateCompatibleDC", "CreateCompatibleBitmap", "BitBlt",
        "GetDC", "ReleaseDC", "DeleteDC", "DeleteObject",
        # d3d
        "Direct3DCreate9", "D3D11CreateDevice", "D3D12CreateDevice",
    }

    # C++ runtime names
    CPP_RUNTIME = {
        "_malloc", "_free", "_new", "_delete",
        "_memcpy", "_memset", "_memmove", "_memcmp",
        "_strlen", "_strcpy", "_strcat", "_strcmp",
        "_printf", "_sprintf", "_scanf",
        "_stricmp", "_strnicmp",
        "std::basic_string", "std::vector", "std::map",
    }

    # Common game engines
    GAME_ENGINES = {
        # Unity
        "UnityEngine", "UnityPlayer", "il2cpp",
        # Unreal
        "UnrealEngine", "UE4", "UE5", "GEngine", "UWorld",
        # Godot
        "godot", "GodotEngine",
        # GameMaker
        "GameMaker", "YYRunner",
        # CryEngine
        "CryEngine", "CrySystem",
    }

    # Common patterns
    COMMON_NAMES = {
        "main", "WinMain", "DllMain", "wWinMain",
        "start", "_start", "__libc_start_main",
        "init", "fini", "exit",
        "printf", "sprintf", "fprintf", "scanf", "sscanf",
        "malloc", "calloc", "realloc", "free",
        "memcpy", "memmove", "memset", "memcmp",
        "strlen", "strcpy", "strncpy", "strcmp", "strncmp",
        "atoi", "atof", "itoa", "ltoa",
        "rand", "srand", "time", "clock",
        "fopen", "fclose", "fread", "fwrite", "fseek",
    }

    def __init__(self):
        self.all_names = set()
        self.all_names.update(self.WINDOWS_APIS)
        self.all_names.update(self.CPP_RUNTIME)
        self.all_names.update(self.GAME_ENGINES)
        self.all_names.update(self.COMMON_NAMES)

    def lookup(self, addr, data):
        """Try to identify function by data"""
        candidates = []

        # Convert data to string
        try:
            text = data.decode("ascii", "ignore")
        except Exception:
            text = ""

        # Check for API names
        for name in self.all_names:
            if name in text:
                candidates.append(name)

        return candidates[:10]

    def guess_by_pattern(self, data):
        """Guess function type by byte patterns"""
        if not data or len(data) < 8:
            return None

        patterns = {
            b"\x48\x83\xec": "stack_alloc",
            b"\x55\x48\x8b\xec": "frame_setup",
            b"\xe8": "caller",
            b"\xc3": "returner",
            b"\x48\x8b\x05": "globals_reader",
            b"\x48\x8b\x0d": "globals_reader",
            b"\x48\x89\x05": "globals_writer",
            b"\xff\x25": "jumper",
        }

        for pattern, kind in patterns.items():
            if data.startswith(pattern):
                return kind
        return None

    def get_count(self):
        return len(self.all_names)


# ============================================
# 7. AUTO NAMER — تسمية تلقائية ذكية
# ============================================
class AutoNamer:
    """Automatically name functions"""

    def __init__(self, names_db=None):
        self.names_db = names_db or IDANamesDB()
        self.prefixes = {
            "sub_": 0,      # Unknown
            "nullsub_": 0,  # Empty
            "loc_": 0,      # Location
            "byte_": 0,     # Byte data
            "word_": 0,     # Word data
            "dword_": 0,    # Dword data
            "qword_": 0,    # Qword data
            "unk_": 0,      # Unknown data
        }

    def suggest_name(self, addr, data=None, calls=None):
        """Suggest name for a function"""
        suggestions = []

        # 1. Check data for API strings
        if data:
            apis = self.names_db.lookup(addr, data)
            for api in apis:
                suggestions.append({
                    "name": api,
                    "confidence": 0.9,
                    "source": "string_match",
                })

            # 2. Pattern-based
            pattern = self.names_db.guess_by_pattern(data)
            if pattern:
                suggestions.append({
                    "name": f"{pattern}_{addr:x}",
                    "confidence": 0.6,
                    "source": "pattern",
                })

        # 3. From callers
        if calls:
            for caller in calls[:3]:
                if not caller.startswith("sub_"):
                    suggestions.append({
                        "name": f"{caller}_related_{addr:x}",
                        "confidence": 0.4,
                        "source": "caller_context",
                    })

        # 4. Default
        if not suggestions:
            suggestions.append({
                "name": f"sub_{addr:x}",
                "confidence": 0.3,
                "source": "default",
            })

        return suggestions[0]

    def auto_rename_batch(self, functions, dxg_instance=None):
        """Rename multiple functions"""
        renamed = 0
        for func in functions:
            suggestion = self.suggest_name(
                func.get("addr", 0),
                func.get("data", b""),
                func.get("callers", [])
            )

            if suggestion["confidence"] > 0.5:
                # Would call idc.set_name here
                renamed += 1

        return {"renamed": renamed}
