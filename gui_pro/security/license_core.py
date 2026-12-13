"""
License Core — PRO Edition
Full access forever. No expiry. No trial.
"""
import hmac
import hashlib
import base64
import re


class LicenseCore:
    SECRET = b"DXG-MIUI-PRO-EDITION-SECRET-2026-V32"
    PREFIX = "DXG"
    UNIVERSAL_KEYS = ["1", "2", "3", "4"]
    PRO_KEY = "DXG-PRO-2026-FOREVER-FULL"

    @classmethod
    def _sign(cls, data):
        sig = hmac.new(cls.SECRET, data, hashlib.sha256).digest()
        return base64.b32encode(sig).decode().rstrip("=")

    @classmethod
    def generate_key(cls, hardware_id, owner="miui"):
        sig = cls._sign(hardware_id.encode() + owner.encode())
        clean = "".join(c for c in sig.upper() if c.isalnum())
        clean = clean[:12].ljust(12, "X")
        formatted = "-".join(clean[i:i+4] for i in range(0, 12, 4))
        return f"DXG-PRO-{formatted}"

    @classmethod
    def verify_key(cls, key, hardware_id):
        key = key.strip().upper()

        if key in cls.UNIVERSAL_KEYS:
            return {"valid": True, "info": {"type": "universal"}}

        if key == cls.PRO_KEY:
            return {"valid": True, "info": {"type": "pro_master"}}

        try:
            if not key.startswith("DXG-PRO-"):
                return {"valid": False, "error": "Invalid format"}
            parts = key.split("-")
            if len(parts) != 4:
                return {"valid": False, "error": "Invalid format"}
            key_body = parts[2] + parts[3]
            for owner in ["miui", "user", "pro", "dxg"]:
                expected = cls.generate_key(hardware_id, owner)
                expected_body = expected.split("-", 2)[2].replace("-", "")
                if key_body == expected_body:
                    return {"valid": True, "info": {"type": "hardware"}}
            return {"valid": False, "error": "Key mismatch"}
        except Exception as e:
            return {"valid": False, "error": str(e)}

    @classmethod
    def validate_format(cls, key):
        if not key:
            return False
        key = key.strip().upper()
        if key in cls.UNIVERSAL_KEYS:
            return True
        if key == cls.PRO_KEY:
            return True
        return bool(re.match(r"^DXG-PRO(-[A-Z0-9]{4}){3}$", key))

    @classmethod
    def get_pro_info(cls):
        return {
            "edition": "PRO",
            "access": "Full",
            "expiry": "Never",
            "features": "All unlocked",
            "universal_keys": cls.UNIVERSAL_KEYS,
            "pro_master_key": cls.PRO_KEY,
        }
