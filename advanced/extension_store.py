"""
Extension Store - Local marketplace for DXG extensions
"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import APP_DATA


class ExtensionStore:
    """Manage extension marketplace (local)"""

    def __init__(self):
        self.store_dir = APP_DATA / "extension_store"
        self.store_dir.mkdir(parents=True, exist_ok=True)
        self.installed_dir = APP_DATA / "extensions"
        self.index_file = self.store_dir / "index.json"
        self.index = self._load_index()

    def _load_index(self):
        if self.index_file.exists():
            try:
                return json.loads(self.index_file.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {"extensions": []}

    def _save_index(self):
        self.index_file.write_text(
            json.dumps(self.index, indent=2),
            encoding="utf-8"
        )

    def register_extension(self, name, description, author, version, code):
        """Register a new extension"""
        ext = {
            "name": name,
            "description": description,
            "author": author,
            "version": version,
            "code": code,
            "installs": 0,
            "rating": 0.0,
        }
        self.index["extensions"].append(ext)
        self._save_index()
        return ext

    def list_all(self):
        return self.index.get("extensions", [])

    def install(self, name):
        """Install an extension by name"""
        for ext in self.index["extensions"]:
            if ext["name"] == name:
                # Write code to extensions dir
                out = self.installed_dir / f"{name}.py"
                out.write_text(ext["code"], encoding="utf-8")
                ext["installs"] += 1
                self._save_index()
                return {"installed": str(out)}
        return {"error": f"Extension not found: {name}"}

    def uninstall(self, name):
        """Uninstall extension"""
        target = self.installed_dir / f"{name}.py"
        if target.exists():
            target.unlink()
            return {"uninstalled": name}
        return {"error": "Not installed"}

    def search(self, query):
        q = query.lower()
        return [
            e for e in self.index["extensions"]
            if q in e["name"].lower() or q in e["description"].lower()
        ]

    def stats(self):
        return {
            "total_extensions": len(self.index["extensions"]),
            "total_installs": sum(e.get("installs", 0) for e in self.index["extensions"]),
        }
