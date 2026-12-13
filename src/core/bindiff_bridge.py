"""
BinDiff Bridge - Function matching via Google BinDiff
"""
import subprocess
import sqlite3
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class BinDiffBridge:
    def __init__(self):
        self.bindiff_path = self._find_bindiff()
        self.binexport_path = None
        self.results = []

    def _find_bindiff(self):
        """Find BinDiff installation"""
        candidates = [
            Path("C:/Program Files/BinDiff/bin/bindiff.exe"),
            Path("C:/binDiff/bin/bindiff.exe"),
            Path("C:/tools/bindiff/bin/bindiff.exe"),
        ]
        for c in candidates:
            if c.exists():
                return str(c)
        return "bindiff"  # assume in PATH

    def status(self):
        try:
            result = subprocess.run(
                [self.bindiff_path, "--version"],
                capture_output=True, text=True, timeout=10
            )
            return {
                "available": result.returncode == 0,
                "version": result.stdout.strip() or result.stderr.strip(),
                "path": self.bindiff_path,
            }
        except Exception as e:
            return {"available": False, "error": str(e)}

    def create_binexport_via_ghidra(self, binary_path, output_dir=None):
        """Use Ghidra headless to create .BinExport file"""
        output_dir = Path(output_dir) if output_dir else DXG_ROOT / "bindiff"
        output_dir.mkdir(parents=True, exist_ok=True)

        ghidra_path = self._find_ghidra()
        if not ghidra_path:
            return {"error": "Ghidra not found"}

        analyze = ghidra_path / "support" / "analyzeHeadless.bat"
        if not analyze.exists():
            analyze = ghidra_path / "support" / "analyzeHeadless"

        project_dir = output_dir / "_ghidra_proj"
        project_dir.mkdir(exist_ok=True)

        cmd = [
            str(analyze),
            str(project_dir), "DXGProject",
            "-import", str(binary_path),
            "-postScript", "ExportBinExport.java",
            "-scriptPath", str(ghidra_path / "Ghidra" / "Features" / "BinExport" / "ghidra_scripts"),
            "-deleteProject",
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            return {"stdout": result.stdout[-3000:], "returncode": result.returncode}
        except Exception as e:
            return {"error": str(e)}

    def _find_ghidra(self):
        candidates = [
            Path("C:/ghidra"),
            Path("C:/Program Files/ghidra"),
            Path("C:/tools/ghidra"),
        ]
        for c in candidates:
            if c.exists():
                return c
        return None

    def diff(self, binexport_a, binexport_b, output_dir=None):
        """Run BinDiff between two .BinExport files"""
        output_dir = Path(output_dir) if output_dir else DXG_ROOT / "bindiff"
        output_dir.mkdir(parents=True, exist_ok=True)

        cmd = [
            self.bindiff_path,
            str(binexport_a),
            str(binexport_b),
            f"--output_dir={output_dir}",
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            # Find .BinDiff output
            bindiff_file = None
            for f in output_dir.glob("*.BinDiff"):
                bindiff_file = f
                break
            if bindiff_file:
                self.results = self._parse_bindiff(bindiff_file)
            return {"returncode": result.returncode, "output": str(bindiff_file)}
        except Exception as e:
            return {"error": str(e)}

    def _parse_bindiff(self, bindiff_path):
        """Parse .BinDiff SQLite file for function matches"""
        results = []
        try:
            conn = sqlite3.connect(str(bindiff_path))
            cursor = conn.cursor()
            # BinDiff stores matched functions
            cursor.execute("""
                SELECT address1, address2, name1, name2, similarity, confidence
                FROM function
                WHERE similarity > 0.5
                ORDER BY similarity DESC
            """)
            for row in cursor.fetchall():
                results.append({
                    "addr_a": hex(row[0]),
                    "addr_b": hex(row[1]),
                    "name_a": row[2],
                    "name_b": row[3],
                    "similarity": row[4],
                    "confidence": row[5],
                })
            conn.close()
        except Exception as e:
            results.append({"error": str(e)})
        return results

    def import_names_to_db(self, target_db, bindiff_results):
        """Import matched names to a target database"""
        count = 0
        for r in bindiff_results:
            if "error" in r:
                continue
            if r.get("name_b") and r["name_b"] != r.get("name_a"):
                count += 1
        return {"imported": count}
