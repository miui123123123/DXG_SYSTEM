"""
Obfuscation Engine - Detect & Bypass obfuscation
"""
import re
from collections import Counter


class ObfuscationEngine:
    def __init__(self, disasm=None):
        self.disasm = disasm
        self.detections = []

    def detect_control_flow_flattening(self, code_bytes):
        """Detect CFF - dispatch loop pattern"""
        # Look for repeated indirect jumps
        jmp_count = code_bytes.count(b"\xff\x25")  # jmp [rip+...]
        jmp_count += code_bytes.count(b"\xff\xe0")  # jmp rax
        jmp_count += code_bytes.count(b"\xff\xe1")  # jmp rcx

        if jmp_count > len(code_bytes) // 32:
            self.detections.append({
                "type": "control_flow_flattening",
                "severity": "high",
                "count": jmp_count,
            })
            return True
        return False

    def detect_string_encryption(self, code_bytes):
        """Detect XOR loops commonly used for string encryption"""
        xor_count = code_bytes.count(b"\x30")  # XOR opcodes
        xor_count += code_bytes.count(b"\x31")
        xor_count += code_bytes.count(b"\x32")
        xor_count += code_bytes.count(b"\x33")
        xor_count += code_bytes.count(b"\x34")
        xor_count += code_bytes.count(b"\x35")

        if xor_count > len(code_bytes) // 16:
            self.detections.append({
                "type": "string_encryption",
                "severity": "medium",
                "count": xor_count,
            })
            return True
        return False

    def detect_vm_protection(self, code_bytes):
        """Detect VMProtect-style patterns"""
        # Look for many dispatches and handlers
        dispatches = code_bytes.count(b"\xff\x24\xc5")  # jmp [rax*8+...]
        dispatches += code_bytes.count(b"\xff\x24\xc4")  # jmp [rsp+rax*8]

        if dispatches > 3:
            self.detections.append({
                "type": "vm_protection",
                "severity": "critical",
                "count": dispatches,
            })
            return True
        return False

    def detect_packers(self, sections):
        """Detect common packers by section names"""
        known_packers = {
            ".vmp0": "VMProtect",
            ".vmp1": "VMProtect",
            ".themida": "Themida",
            ".winlice": "WinLicense",
            "UPX0": "UPX",
            "UPX1": "UPX",
            ".aspack": "ASPack",
            ".packed": "Generic Packer",
            ".enigma1": "Enigma",
            ".enigma2": "Enigma",
        }
        found = []
        for sec in sections:
            name = sec.get("name", "")
            for k, v in known_packers.items():
                if k.lower() in name.lower():
                    found.append({"section": name, "packer": v})
                    self.detections.append({
                        "type": "packer",
                        "packer": v,
                        "severity": "high",
                    })
        return found

    def deobfuscate_strings(self, data, key=None):
        """Deobfuscate strings with XOR (try common keys)"""
        if not data:
            return []

        results = []
        if key is None:
            # Try common keys
            for k in range(1, 256):
                decoded = bytes(b ^ k for b in data)
                # Check if looks like text
                text_ratio = sum(1 for c in decoded if 0x20 <= c < 0x7F) / max(len(decoded), 1)
                if text_ratio > 0.8:
                    results.append({
                        "key": k,
                        "decoded": decoded.decode("ascii", "ignore"),
                        "confidence": text_ratio,
                    })
        else:
            decoded = bytes(b ^ key for b in data)
            results.append({
                "key": key,
                "decoded": decoded.decode("ascii", "ignore"),
            })
        return results

    def report(self):
        return {"detections": self.detections, "count": len(self.detections)}
