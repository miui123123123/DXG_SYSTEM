"""
Meaning Extractor - يستخرج معنى الدوال من كل المصادر

يجمع:
- السلوك (behavior)
- API calls (api_correlator)
- Strings (traced)
- Call graph (who calls whom)
- Memory patterns

ثم يولّد اسم ومعنى دقيق
"""
import re
from collections import Counter


class MeaningExtractor:
    """Extract meaning from all sources"""

    def __init__(self):
        self.functions = {}

    def add_function(self, key, info):
        """Add function info from various sources"""
        if key not in self.functions:
            self.functions[key] = {
                "key": key,
                "call_count": 0,
                "callers": set(),
                "callees": set(),
                "apis": [],
                "strings_read": set(),
                "strings_written": set(),
                "writes_globals": False,
                "reads_globals": False,
                "hints": [],
            }
        self.functions[key].update(info)

    def extract(self, behavior_report=None, api_report=None, call_tree=None):
        """Extract meaning from all reports"""
        if behavior_report:
            for f in behavior_report.get("functions", []):
                self.add_function(f["key"], {
                    "call_count": f.get("call_count", 0),
                    "strings_read": set(f.get("strings_read", [])),
                })

        if api_report:
            for f in api_report.get("functions", []):
                self.add_function(f["key"], {
                    "apis": f.get("apis", []),
                    "role": f.get("role"),
                })

        return self._build_meanings()

    def _build_meanings(self):
        """Build final meanings"""
        meanings = []
        for key, f in self.functions.items():
            meaning = self._analyze(f)
            meanings.append(meaning)
        return meanings

    def _analyze(self, f):
        """Analyze one function"""
        signals = []
        role = f.get("role", "unknown")

        # From strings
        for s in f.get("strings_read", []):
            s_lower = s.lower()
            if any(kw in s_lower for kw in ["player", "character", "hero"]):
                signals.append("player_related")
            if any(kw in s_lower for kw in ["health", "hp", "life"]):
                signals.append("health_related")
            if any(kw in s_lower for kw in ["score", "points"]):
                signals.append("score_related")
            if any(kw in s_lower for kw in ["level", "stage", "map"]):
                signals.append("level_related")
            if any(kw in s_lower for kw in ["weapon", "gun", "sword"]):
                signals.append("weapon_related")
            if any(kw in s_lower for kw in ["enemy", "monster", "boss"]):
                signals.append("enemy_related")
            if any(kw in s_lower for kw in ["menu", "button", "ui"]):
                signals.append("menu_related")
            if any(kw in s_lower for kw in ["save", "load", "slot"]):
                signals.append("save_load")
            if ".ini" in s_lower or ".cfg" in s_lower or ".conf" in s_lower:
                signals.append("config")
            if ".exe" in s_lower or ".dll" in s_lower:
                signals.append("binary_related")
            if s.startswith("http://") or s.startswith("https://"):
                signals.append("url")
            if "%.2f" in s or "%d" in s:
                signals.append("format_string")

        # From APIs
        for api in f.get("apis", []):
            if "crypt" in api.lower():
                signals.append("crypto")
            if "network" in api.lower() or "socket" in api.lower():
                signals.append("network")
            if "file" in api.lower():
                signals.append("file_io")
            if "input" in api.lower() or "key" in api.lower():
                signals.append("input")

        # Build name
        name = self._build_name(role, signals, f)

        return {
            "key": f["key"],
            "role": role,
            "signals": sorted(set(signals)),
            "suggested_name": name,
            "call_count": f.get("call_count", 0),
            "callers_count": len(f.get("callers", [])),
            "apis_count": len(f.get("apis", [])),
            "strings_count": len(f.get("strings_read", [])),
        }

    def _build_name(self, role, signals, f):
        """Build descriptive name"""
        if role and role != "unknown":
            base = role
        elif signals:
            base = signals[0]
        else:
            base = "process"

        # Add prefix based on signals
        if "player_related" in signals:
            base = "Player" + base.title()
        elif "health_related" in signals:
            base = "Health" + base.title()
        elif "score_related" in signals:
            base = "Score" + base.title()
        elif "weapon_related" in signals:
            base = "Weapon" + base.title()
        elif "enemy_related" in signals:
            base = "Enemy" + base.title()
        elif "save_load" in signals:
            base = "SaveLoad"

        # Add suffix
        if f.get("writes_globals"):
            base += "_w"
        if f.get("reads_globals"):
            base += "_r"

        # Clean
        base = re.sub(r"[^a-zA-Z0-9_]", "_", base)
        base = re.sub(r"_+", "_", base).strip("_")

        return base or "unnamed"

    def report(self):
        return {
            "total": len(self.functions),
            "meanings": [self._analyze(f) for f in self.functions.values()][:500],
        }
