"""Patch Manager - Manage all patches"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class PatchManager:
    def __init__(self):
        self.patches = []
        self.history = []

    def add_patch(self, addr, original, new, comment=""):
        p = {
            "addr": addr,
            "original": original.hex() if isinstance(original, bytes) else original,
            "new": new.hex() if isinstance(new, bytes) else new,
            "comment": comment,
        }
        self.patches.append(p)
        self.history.append({"action": "add", "patch": p})
        return p

    def remove_patch(self, addr):
        self.patches = [p for p in self.patches if p["addr"] != addr]
        return True

    def export(self, name="patches.json"):
        out = DXG_ROOT / "reports" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps({
            "patches": self.patches,
            "history": self.history,
        }, indent=2), encoding="utf-8")
        return out

    def stats(self):
        return {
            "total_patches": len(self.patches),
            "history": len(self.history),
        }
