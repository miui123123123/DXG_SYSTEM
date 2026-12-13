"""
RetDec Bridge - Fallback decompiler (MIT license)
"""
import subprocess
import time
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class RetDecBridge:
    def __init__(self):
        self.retdec_dir = self._find_retdec()
        self.executable = self._find_executable()

    def _find_retdec(self):
        local = DXG_ROOT / "tools" / "retdec"
        if local.exists():
            return local
        for p in [Path("C:/retdec"), Path("/opt/retdec")]:
            if p.exists():
                return p
        return None

    def _find_executable(self):
        if not self.retdec_dir:
            return None
        for name in ["retdec-decompiler.exe", "retdec-decompiler"]:
            p = self.retdec_dir / "bin" / name
            if p.exists():
                return str(p)
        return None

    def status(self):
        return {
            "available": bool(self.executable),
            "dir": str(self.retdec_dir) if self.retdec_dir else None,
            "exe": self.executable,
        }

    def decompile(self, binary_path, output_dir=None, timeout=900):
        if not self.executable:
            return {"error": "RetDec not installed"}

        output_dir = Path(output_dir) if output_dir else DXG_ROOT / "decompiled" / "retdec"
        output_dir.mkdir(parents=True, exist_ok=True)

        out_c = output_dir / f"{Path(binary_path).stem}.c"

        cmd = [
            self.executable,
            str(binary_path),
            "-o", str(out_c),
            "--cleanup",
        ]

        start = time.time()
        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            return {"error": f"Timeout after {timeout}s"}

        elapsed = time.time() - start

        return {
            "elapsed": round(elapsed, 2),
            "returncode": result.returncode,
            "output": str(out_c),
            "exists": out_c.exists(),
            "size": out_c.stat().st_size if out_c.exists() else 0,
        }
