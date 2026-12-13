"""
API Correlator - يربط API calls بالمعنى الحقيقي

مثال:
- FUN_401000 calls CreateFileA
- FUN_401000 calls ReadFile
- FUN_401000 reads string "config.ini"
→ نستنتج: FUN_401000 = LoadConfig()
"""
import re
from collections import defaultdict


class APICorrelator:
    """Correlate API calls to meaningful function names"""

    # API → semantic role
    API_PATTERNS = {
        # File I/O
        "CreateFile": "open_file",
        "ReadFile": "read_file",
        "WriteFile": "write_file",
        "CloseHandle": "close_handle",
        "DeleteFile": "delete_file",
        "MoveFile": "move_file",
        "CopyFile": "copy_file",
        "FindFirstFile": "list_files",

        # Memory
        "VirtualAlloc": "allocate_memory",
        "VirtualFree": "free_memory",
        "HeapAlloc": "heap_alloc",
        "HeapFree": "heap_free",
        "VirtualProtect": "change_protection",
        "LocalAlloc": "local_alloc",

        # Process
        "CreateProcess": "spawn_process",
        "OpenProcess": "open_process",
        "TerminateProcess": "kill_process",
        "CreateThread": "create_thread",
        "ResumeThread": "resume_thread",
        "SuspendThread": "suspend_thread",

        # Registry
        "RegOpenKey": "open_registry",
        "RegQueryValue": "read_registry",
        "RegSetValue": "write_registry",
        "RegCloseKey": "close_registry",

        # Network
        "socket": "create_socket",
        "connect": "connect_socket",
        "send": "send_data",
        "recv": "recv_data",
        "sendto": "sendto_data",
        "recvfrom": "recvfrom_data",
        "bind": "bind_socket",
        "listen": "listen_socket",
        "accept": "accept_connection",
        "WSAStartup": "init_winsock",
        "closesocket": "close_socket",
        "gethostbyname": "resolve_host",

        # Crypto
        "CryptEncrypt": "encrypt_data",
        "CryptDecrypt": "decrypt_data",
        "CryptGenKey": "generate_key",
        "CryptHashData": "hash_data",
        "BCryptEncrypt": "bcrypt_encrypt",
        "BCryptDecrypt": "bcrypt_decrypt",
        "BCryptGenerateSymmetricKey": "bcrypt_gen_key",

        # Input
        "GetAsyncKeyState": "poll_keyboard",
        "GetKeyState": "check_key",
        "SetWindowsHookEx": "install_hook",
        "GetCursorPos": "get_cursor",
        "SetCursorPos": "set_cursor",

        # Graphics
        "CreateWindow": "create_window",
        "ShowWindow": "show_window",
        "MessageBox": "show_message",
        "BitBlt": "bit_blit",
        "GetDC": "get_device_context",
        "TextOut": "draw_text",

        # Time
        "GetTickCount": "get_time",
        "QueryPerformanceCounter": "get_precise_time",
        "Sleep": "sleep",
        "SetTimer": "set_timer",

        # Strings
        "lstrlen": "str_len",
        "lstrcmp": "str_compare",
        "lstrcpy": "str_copy",
        "MultiByteToWideChar": "mb_to_wc",
        "WideCharToMultiByte": "wc_to_mb",

        # Console
        "WriteConsole": "console_output",
        "ReadConsole": "console_input",

        # Debug
        "OutputDebugString": "debug_output",
        "IsDebuggerPresent": "check_debugger",
    }

    # API sequence → higher meaning
    API_SEQUENCES = {
        # File loading
        ("CreateFile", "ReadFile", "CloseHandle"): "load_file",
        ("CreateFile", "WriteFile", "CloseHandle"): "save_file",
        ("CreateFile", "ReadFile", "CloseHandle", "VirtualAlloc"): "load_and_process",

        # Network
        ("WSAStartup", "socket", "connect"): "init_network",
        ("socket", "send", "recv", "closesocket"): "network_conversation",
        ("WSAStartup", "socket", "bind", "listen", "accept"): "start_server",

        # Crypto
        ("CryptGenKey", "CryptEncrypt"): "encrypt_flow",
        ("CryptGenKey", "CryptDecrypt"): "decrypt_flow",

        # Registry
        ("RegOpenKey", "RegQueryValue"): "read_config",
        ("RegOpenKey", "RegSetValue"): "write_config",
    }

    def __init__(self):
        self.function_apis = defaultdict(list)  # func → [api, ...]

    def add_call(self, function_key, api_name):
        """Add an API call to a function"""
        # Normalize API name
        clean_api = re.sub(r"[AW]$", "", api_name)  # Remove A/W suffix
        self.function_apis[function_key].append(clean_api)

    def infer_role(self, function_key):
        """Infer the function's role from its APIs"""
        apis = self.function_apis.get(function_key, [])
        if not apis:
            return {"role": "unknown", "confidence": 0.0}

        # Match against API patterns
        matches = []
        for api in set(apis):
            for pattern, role in self.API_PATTERNS.items():
                if pattern.lower() in api.lower():
                    matches.append(role)

        # Match API sequences
        sequence_match = None
        api_set = [a for a in apis]
        for seq, meaning in self.API_SEQUENCES.items():
            # Check if sequence appears as subsequence
            idx = 0
            for a in seq:
                found = False
                for i in range(idx, len(api_set)):
                    if seq[idx].lower() in api_set[i].lower() or \
                       api_set[i].lower() in seq[idx].lower():
                        idx = i + 1
                        found = True
                        break
                if not found:
                    break
            if idx == len(seq):
                sequence_match = meaning
                break

        # Score
        if sequence_match:
            return {
                "role": sequence_match,
                "confidence": 0.95,
                "apis": list(set(apis)),
                "method": "sequence_match",
            }
        elif matches:
            return {
                "role": matches[0],
                "confidence": 0.7,
                "apis": list(set(apis)),
                "method": "api_pattern",
            }
        return {"role": "generic", "confidence": 0.3}

    def suggest_name(self, function_key, current_name="FUN_unknown"):
        """Suggest a better name"""
        role = self.infer_role(function_key)
        if role["confidence"] < 0.5:
            return current_name

        # Convert role to CamelCase
        parts = role["role"].split("_")
        suggested = "".join(p.capitalize() for p in parts)

        return suggested

    def report(self):
        return {
            "total_functions": len(self.function_apis),
            "functions": [
                {
                    "key": k,
                    **self.infer_role(k),
                    "suggested_name": self.suggest_name(k),
                }
                for k in list(self.function_apis.keys())[:200]
            ],
        }
