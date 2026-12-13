"""Decompiler Bridge - Ghidra headless / retdec optional"""
import subprocess
import tempfile
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class Decompiler:
    def __init__(self):
        self.ghidra_path = None
        self.retdec_path = None
        self._detect()

    def _detect(self):
        # Common install locations on Windows
        candidates_ghidra = [
            Path("C:/ghidra"),
            Path("C:/Program Files/ghidra"),
        ]
        for c in candidates_ghidra:
            if c.exists():
                self.ghidra_path = c
                break

        candidates_retdec = [
            Path("C:/retdec"),
        ]
        for c in candidates_retdec:
            if c.exists():
                self.retdec_path = c
                break

    def status(self):
        return {
            "ghidra": str(self.ghidra_path) if self.ghidra_path else "not found",
            "retdec": str(self.retdec_path) if self.retdec_path else "not found",
        }

    def decompile_ghidra(self, binary_path, output_dir=None):
        if not self.ghidra_path:
            return {"error": "Ghidra not installed"}
        output_dir = Path(output_dir) if output_dir else DXG_ROOT / "source"
        output_dir.mkdir(parents=True, exist_ok=True)

        analyze = self.ghidra_path / "support" / "analyzeHeadless.bat"
        if not analyze.exists():
            analyze = self.ghidra_path / "support" / "analyzeHeadless"

        project_dir = output_dir / "_ghidra_project"
        project_dir.mkdir(exist_ok=True)

        cmd = [
            str(analyze),
            str(project_dir), "DXGProject",
            "-import", str(binary_path),
            "-postScript", "ExportToC.java",
            "-deleteProject",
        ]
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
            return {
                "stdout": result.stdout[-5000:],
                "stderr": result.stderr[-5000:],
                "output_dir": str(output_dir),
            }
        except Exception as e:
            return {"error": str(e)}
