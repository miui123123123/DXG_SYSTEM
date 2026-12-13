"""Map Builder - Full game layout map"""
import json
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class MapBuilder:
    def __init__(self, pid, proc_name):
        self.pid = pid
        self.proc_name = proc_name
        self.modules = []
        self.regions = []
        self.functions = []
        self.strings = []

    def add_module(self, name, base, size, path=""):
        self.modules.append({"name": name, "base": hex(base), "size": size, "path": path})

    def add_region(self, base, size, perms, path):
        self.regions.append({"base": hex(base), "size": size, "perms": perms, "path": path})

    def add_function(self, addr, name="unknown", module=""):
        self.functions.append({"addr": hex(addr), "name": name, "module": module})

    def add_string(self, addr, text, encoding="utf8"):
        self.strings.append({"addr": hex(addr), "text": text[:200], "enc": encoding})

    def save(self, name="map.json"):
        out = DXG_ROOT / "reports" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        payload = {
            "game": self.proc_name,
            "pid": self.pid,
            "generated": datetime.now().isoformat(),
            "stats": {
                "modules": len(self.modules),
                "regions": len(self.regions),
                "functions": len(self.functions),
                "strings": len(self.strings),
            },
            "modules": self.modules,
            "regions": self.regions,
            "functions": self.functions[:5000],
            "strings": self.strings[:2000],
        }
        out.write_text(json.dumps(payload, indent=2, default=str), encoding="utf-8")
        return out
