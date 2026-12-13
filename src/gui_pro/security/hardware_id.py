"""Hardware ID"""
import hashlib
import platform
import uuid
import os


class HardwareID:
    @staticmethod
    def get():
        try:
            parts = [
                platform.node(),
                platform.machine(),
                platform.system(),
                str(uuid.getnode()),
            ]
            try:
                parts.append(os.environ.get("USERNAME", ""))
                parts.append(os.environ.get("USER", ""))
            except Exception:
                pass
            combined = "|".join(parts)
            return hashlib.sha256(combined.encode()).hexdigest()[:32]
        except Exception:
            return hashlib.sha256(str(uuid.uuid4()).encode()).hexdigest()[:32]

    @staticmethod
    def short():
        return HardwareID.get()[:8].upper()
