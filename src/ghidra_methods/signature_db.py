"""
Signature Database - Reimplements Ghidra's signature format

Reference: ghidra/Features/Base/src/main/help/help/topics/FunctionID/
"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import APP_DATA


class SignatureDB:
    """Signature database manager"""

    def __init__(self):
        self.db_dir = APP_DATA / "signatures" / "ghidra_db"
        self.db_dir.mkdir(parents=True, exist_ok=True)
        self.entries = []

    def load_fid(self, fid_path):
        """Load a .fid file (Ghidra format)"""
        fid_path = Path(fid_path)
        if not fid_path.exists():
            return {"error": "File not found"}

        try:
            content = fid_path.read_text(encoding="utf-8", errors="ignore")
            # Simplified parsing
            count = 0
            for line in content.split("\n"):
                line = line.strip()
                if line.startswith("0x") and "::" in line:
                    parts = line.split("::")
                    self.entries.append({
                        "hash": parts[0].strip(),
                        "name": parts[1].strip() if len(parts) > 1 else "unknown",
                    })
                    count += 1
            return {"loaded": count}
        except Exception as e:
            return {"error": str(e)}

    def load_json_db(self, json_path):
        """Load JSON signature database"""
        try:
            data = json.loads(Path(json_path).read_text(encoding="utf-8"))
            for entry in data.get("functions", []):
                self.entries.append(entry)
            return {"loaded": len(data.get("functions", []))}
        except Exception as e:
            return {"error": str(e)}

    def save_json_db(self, name="signatures.json"):
        out = self.db_dir / name
        out.write_text(
            json.dumps({"functions": self.entries}, indent=2),
            encoding="utf-8"
        )
        return out

    def add_entry(self, hash_val, name, library="unknown"):
        self.entries.append({
            "hash": hash_val,
            "name": name,
            "library": library,
        })

    def lookup(self, hash_val):
        for e in self.entries:
            if e.get("hash") == hash_val:
                return e
        return None

    def stats(self):
        return {"entries": len(self.entries)}
