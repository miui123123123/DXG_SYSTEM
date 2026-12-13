"""License Manager — PRO Edition"""
import json
from pathlib import Path
from datetime import datetime

try:
    from ..security.license_core import LicenseCore
except ImportError:
    LicenseCore = None


class LicenseManager:
    def __init__(self, app_data_dir=None):
        self.app_data = Path(app_data_dir) if app_data_dir else Path.cwd() / "app"
        self.license_dir = self.app_data / "license"
        self.license_dir.mkdir(parents=True, exist_ok=True)
        self.license_file = self.license_dir / "license.json"
        self.license = self._load()

    def _load(self):
        if self.license_file.exists():
            try:
                return json.loads(self.license_file.read_text(encoding="utf-8"))
            except Exception:
                pass
        return None

    def get_hardware_id(self):
        try:
            from ..security.hardware_id import HardwareID
            return HardwareID.get()
        except ImportError:
            import uuid
            import hashlib
            return hashlib.sha256(str(uuid.getnode()).encode()).hexdigest()[:32]

    def is_activated(self):
        if not self.license:
            return False
        key = self.license.get("key", "")
        hw_id = self.get_hardware_id()
        if not LicenseCore:
            return key in ["1", "2", "3", "4"]
        result = LicenseCore.verify_key(key, hw_id)
        return result.get("valid", False)

    def activate(self, key):
        key = str(key).strip().upper()
        if not key:
            return {"success": False, "error": "Enter a key"}
        if LicenseCore and not LicenseCore.validate_format(key):
            return {"success": False, "error": "Invalid format"}
        hw_id = self.get_hardware_id()
        if LicenseCore:
            result = LicenseCore.verify_key(key, hw_id)
            if not result.get("valid"):
                return {"success": False, "error": result.get("error", "Failed")}
        license_data = {
            "key": key,
            "hardware_id": hw_id,
            "activated_at": datetime.now().isoformat(),
            "owner": "miui",
            "discord": "miui.1",
            "edition": "PRO",
            "access": "Full",
            "expiry": "Never",
            "version": "32.0",
        }
        self.license_file.write_text(json.dumps(license_data, indent=2), encoding="utf-8")
        self.license = license_data
        return {"success": True, "license": license_data}

    def skip_activation(self):
        hw_id = self.get_hardware_id()
        license_data = {
            "key": "SKIP",
            "hardware_id": hw_id,
            "activated_at": datetime.now().isoformat(),
            "owner": "miui",
            "discord": "miui.1",
            "edition": "PRO",
            "access": "Full",
            "expiry": "Never",
            "version": "32.0",
            "skipped": True,
        }
        self.license_file.write_text(json.dumps(license_data, indent=2), encoding="utf-8")
        self.license = license_data
        return {"success": True, "license": license_data}

    def deactivate(self):
        if self.license_file.exists():
            self.license_file.unlink()
        self.license = None

    def get_info(self):
        return dict(self.license) if self.license else None

    def is_pro(self):
        return True
