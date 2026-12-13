"""
YARA Scanner - Pattern matching with YARA rules
"""
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT

try:
    import yara
    HAS_YARA = True
except ImportError:
    HAS_YARA = False


class YaraScanner:
    def __init__(self):
        self.rules_dir = DXG_ROOT / "signatures" / "yara"
        self.rules_dir.mkdir(parents=True, exist_ok=True)
        self.compiled = None
        self.matches = []

    def available(self):
        return HAS_YARA

    def load_rule(self, path):
        if not HAS_YARA:
            return {"error": "yara not installed"}
        try:
            self.compiled = yara.compile(filepath=str(path))
            return {"status": "loaded"}
        except Exception as e:
            return {"error": str(e)}

    def load_rule_string(self, name, rule_text):
        if not HAS_YARA:
            return {"error": "yara not installed"}
        try:
            self.compiled = yara.compile(source=rule_text)
            return {"status": "loaded", "name": name}
        except Exception as e:
            return {"error": str(e)}

    def load_all_rules(self):
        if not HAS_YARA:
            return {"error": "yara not installed"}
        rule_files = list(self.rules_dir.glob("**/*.yar")) + \
                     list(self.rules_dir.glob("**/*.yara"))
        if not rule_files:
            return {"error": "no rules found"}
        filepaths = {f.stem: str(f) for f in rule_files}
        try:
            self.compiled = yara.compile(filepaths=filepaths)
            return {"loaded": len(rule_files)}
        except Exception as e:
            return {"error": str(e)}

    def scan_data(self, data):
        if not self.compiled:
            return []
        try:
            matches = self.compiled.match(data=data)
            self.matches = matches
            return matches
        except Exception as e:
            return []

    def scan_file(self, path):
        if not self.compiled:
            return []
        try:
            matches = self.compiled.match(filepath=str(path))
            self.matches = matches
            return matches
        except Exception as e:
            return []

    def scan_memory(self, scanner, max_size=64*1024*1024):
        """Scan process memory with rules"""
        if not self.compiled:
            return []
        results = []
        for region in scanner.list_regions(max_size=max_size)[:30]:
            data = scanner.read(region["start"], region["size"])
            if not data:
                continue
            try:
                matches = self.compiled.match(data=data)
                for m in matches:
                    results.append({
                        "rule": m.rule,
                        "region": region["path"],
                        "base": hex(region["start"]),
                        "tags": list(m.tags),
                    })
            except Exception:
                pass
        self.matches = results
        return results

    def create_custom_rule(self, name, pattern_hex, description=""):
        """Create a simple signature rule"""
        rule = f'''
rule {name} {{
    meta:
        description = "{description}"
    strings:
        $a = {{ {pattern_hex} }}
    condition:
        $a
}}
'''
        return self.load_rule_string(name, rule)

    def report(self):
        return {
            "available": HAS_YARA,
            "rules_loaded": self.compiled is not None,
            "matches": len(self.matches),
        }
