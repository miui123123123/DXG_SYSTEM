"""Session Sync - Sync sessions across instances"""
import json
import shutil
import time
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class SessionSync:
    def __init__(self):
        self.sync_dir = DXG_ROOT / "sync"
        self.sync_dir.mkdir(parents=True, exist_ok=True)
        self.manifest = self.sync_dir / "manifest.json"

    def export_session(self, session_dir):
        """Export session for sharing"""
        src = Path(session_dir)
        if not src.exists():
            return {"error": "Not found"}

        export_path = self.sync_dir / f"{src.name}_{int(time.time())}.zip"

        import zipfile
        with zipfile.ZipFile(export_path, "w", zipfile.ZIP_DEFLATED) as z:
            for f in src.rglob("*"):
                if f.is_file():
                    z.write(f, f.relative_to(src.parent))

        return {"exported": str(export_path), "size": export_path.stat().st_size}

    def import_session(self, zip_path, target_dir=None):
        """Import a session"""
        import zipfile
        target = Path(target_dir) if target_dir else DXG_ROOT / "sessions"
        target.mkdir(parents=True, exist_ok=True)

        with zipfile.ZipFile(zip_path, "r") as z:
            z.extractall(target)

        return {"imported": str(target)}

    def list_exports(self):
        return [str(f) for f in self.sync_dir.glob("*.zip")]
