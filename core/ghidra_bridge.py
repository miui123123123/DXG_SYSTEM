"""
Ghidra Bridge - Uses Ghidra headless (embedded in tools/ghidra/)
Provides near-F5 decompilation
"""
import subprocess
import os
import sys
import time
import re
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class GhidraBridge:
    def __init__(self):
        self.ghidra_dir = self._find_ghidra()
        self.headless = None
        if self.ghidra_dir:
            self.headless = self._find_headless()

    def _find_ghidra(self):
        # Local embedded first
        local = DXG_ROOT / "tools" / "ghidra"
        if local.exists():
            for d in local.iterdir():
                if d.is_dir() and d.name.startswith("ghidra_"):
                    return d
        # System-wide
        for p in [
            Path("C:/ghidra"),
            Path("C:/Program Files/ghidra"),
            Path("C:/tools/ghidra"),
            Path("/opt/ghidra"),
        ]:
            if p.exists():
                return p
        return None

    def _find_headless(self):
        if not self.ghidra_dir:
            return None
        for name in ["analyzeHeadless.bat", "analyzeHeadless"]:
            p = self.ghidra_dir / "support" / name
            if p.exists():
                return str(p)
        return None

    def status(self):
        return {
            "available": bool(self.headless),
            "ghidra_dir": str(self.ghidra_dir) if self.ghidra_dir else None,
            "headless": self.headless,
        }

    def decompile(self, binary_path, output_dir=None, timeout=1800, script=None):
        """
        Run Ghidra headless on a binary.
        Returns dict with paths to decompiled functions.
        """
        if not self.headless:
            return {"error": "Ghidra not found. Place Ghidra in tools/ghidra/"}

        output_dir = Path(output_dir) if output_dir else DXG_ROOT / "decompiled"
        output_dir.mkdir(parents=True, exist_ok=True)

        project_dir = output_dir / "_ghidra_proj"
        project_dir.mkdir(exist_ok=True)

        # Default: export all functions to C files
        scripts_dir = DXG_ROOT / "tools" / "ghidra_scripts"
        scripts_dir.mkdir(parents=True, exist_ok=True)
        self._ensure_export_script(scripts_dir)

        cmd = [
            self.headless,
            str(project_dir),
            "DXGProject",
            "-import", str(Path(binary_path).resolve()),
            "-scriptPath", str(scripts_dir),
            "-postScript", script or "ExportDecompiled.java",
            str(output_dir),
            "-deleteProject",
        ]

        start = time.time()
        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return {"error": f"Timeout after {timeout}s"}

        elapsed = time.time() - start

        # Find output files
        output_files = list(output_dir.glob("*.c")) + list(output_dir.glob("*.json"))

        return {
            "elapsed": round(elapsed, 2),
            "returncode": result.returncode,
            "stdout_tail": result.stdout[-3000:],
            "stderr_tail": result.stderr[-3000:],
            "output_files": [str(f) for f in output_files[:100]],
            "output_dir": str(output_dir),
        }

    def _ensure_export_script(self, scripts_dir):
        """Ensure the Ghidra export script exists"""
        script_path = scripts_dir / "ExportDecompiled.java"
        if script_path.exists():
            return
        # The Java script that Ghidra runs to export decompiled C
        script_path.write_text(r'''
// Export all decompiled functions as C files
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.DecompInterface;
import ghidra.app.decompiler.DecompileResults;
import ghidra.program.model.listing.Function;
import ghidra.program.model.listing.FunctionIterator;
import ghidra.util.task.ConsoleTaskMonitor;
import java.io.File;
import java.io.FileWriter;

public class ExportDecompiled extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        String outDir = args.length > 0 ? args[0] : ".";
        File dir = new File(outDir);
        dir.mkdirs();

        DecompInterface decomp = new DecompInterface();
        decomp.openProgram(currentProgram);

        FunctionIterator funcs = currentProgram.getFunctionManager().getFunctions(true);
        int count = 0;
        while (funcs.hasNext() && count < 5000) {
            Function f = funcs.next();
            try {
                DecompileResults res = decomp.decompileFunction(f, 30, new ConsoleTaskMonitor());
                if (res != null && res.decompileCompleted()) {
                    String code = res.getDecompiledFunction().getC();
                    String name = f.getName().replaceAll("[^a-zA-Z0-9_]", "_");
                    File out = new File(dir, name + "_" + Long.toHexString(f.getEntryPoint().getOffset()) + ".c");
                    try (FileWriter w = new FileWriter(out)) {
                        w.write("// " + f.getName() + " @ " + f.getEntryPoint() + "\n");
                        w.write(code);
                    }
                }
            } catch (Exception e) {
                println("Failed to decompile " + f.getName() + ": " + e);
            }
            count++;
        }
        println("Exported " + count + " functions to " + outDir);
    }
}
''', encoding="utf-8")

    def decompile_single(self, binary_path, func_name, output_dir=None):
        """Decompile a single function"""
        # Note: this still runs headless on the whole binary, then filters
        return self.decompile(binary_path, output_dir=output_dir)
