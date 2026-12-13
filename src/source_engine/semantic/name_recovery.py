"""
Name Recovery - Recover REAL names (not guesses)
Uses: RTTI, Symbols, Magic Strings, Source Files
"""
from collections import defaultdict


class NameRecovery:
    """Recover meaningful names from real sources (not guessing)"""

    # API → name hints (fallback only)
    API_HINTS = {
        "CreateFile": "OpenFile",
        "ReadFile": "ReadData",
        "WriteFile": "WriteData",
        "VirtualAlloc": "AllocateMemory",
        "VirtualFree": "FreeMemory",
        "CreateProcess": "StartProcess",
        "CreateThread": "StartThread",
        "RegOpenKey": "OpenRegistry",
        "RegQueryValue": "ReadRegistry",
        "socket": "CreateSocket",
        "connect": "Connect",
        "send": "Send",
        "recv": "Receive",
        "CryptEncrypt": "Encrypt",
        "CryptDecrypt": "Decrypt",
        "GetAsyncKeyState": "CheckKeyboard",
        "MessageBox": "ShowMessage",
    }

    STRING_HINTS = [
        ("player", "Player"), ("health", "Health"), ("hp", "Health"),
        ("score", "Score"), ("level", "Level"), ("weapon", "Weapon"),
        ("damage", "Damage"), ("attack", "Attack"), ("defend", "Defend"),
        ("enemy", "Enemy"), ("boss", "Boss"), ("config", "Config"),
        ("settings", "Settings"), ("save", "Save"), ("load", "Load"),
    ]

    def __init__(self):
        self.names = {}  # addr → {name, source, confidence}
        self.rtti_linker = None

    # ============================================
    # MAIN: Use real names when available
    # ============================================
    def set_rtti_linker(self, linker):
        """Set external RTTI linker"""
        self.rtti_linker = linker

    def recover_real_name(self, addr, current_name, context=None):
        """
        Try to recover REAL name from multiple sources.
        Returns None if no real name found (fallback to guessing).
        """
        # 1. From RTTI linker (highest priority)
        if self.rtti_linker:
            info = self.rtti_linker.get_name(addr)
            if info:
                return {
                    "name": info["name"],
                    "source": info["source"],
                    "confidence": info["confidence"],
                }

        return None

    def suggest_function_name(self, apis, strings, call_count, addr=None, current_name=None):
        """
        Suggest a function name.
        Priority: Real name → API hint → String hint → Fallback
        """
        # 1. Try real name first
        if addr is not None:
            real = self.recover_real_name(addr, current_name)
            if real:
                return real

        # 2. Fallback: guess from APIs
        parts = []
        for api in apis:
            for pattern, name in self.API_HINTS.items():
                if pattern.lower() in api.lower():
                    parts.append(name)
                    break

        # 3. From strings
        for s in strings:
            s_lower = s.lower()
            for keyword, name in self.STRING_HINTS:
                if keyword in s_lower:
                    parts.append(name)
                    break

        if parts:
            if len(parts) >= 2:
                return {
                    "name": f"{parts[0]}And{parts[1]}",
                    "source": "guessed_from_context",
                    "confidence": 0.5,
                }
            return {
                "name": parts[0],
                "source": "guessed",
                "confidence": 0.4,
            }

        # 4. Last resort fallback
        if call_count > 100:
            name = f"HotFunction_{call_count}"
        elif call_count < 5:
            name = "RareFunction"
        else:
            name = "ProcessData"

        return {
            "name": name,
            "source": "fallback",
            "confidence": 0.2,
        }

    def report(self):
        return {"total_named": len(self.names)}
