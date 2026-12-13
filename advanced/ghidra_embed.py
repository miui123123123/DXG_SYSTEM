"""
Ghidra Embedded - Use Ghidra as a library via PyGhidra
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT, APP_DATA


class GhidraEmbed:
    """Use Ghidra headless from Python"""

    def __init__(self):
        self.ghidra_home = self._find_ghidra()

    def _find_ghidra(self):
        # Check bundled first
        bundled = APP_DATA / "ghidra"
        if bundled.exists():
            for d in bundled.iterdir():
                if d.is_dir() and "ghidra" in d.name.lower():
                    return d
        # Check common paths
        for p in [
            Path("C:/ghidra"),
            Path("C:/Program Files/ghidra"),
            Path("/opt/ghidra"),
        ]:
            if p.exists():
                return p
        return None

    def is_available(self):
        return self.ghidra_home is not None

    def try_pyghidra(self):
        """Try to use PyGhidra (Ghidra 11+)"""
        try:
            import pyghidra
            return True
        except ImportError:
            return False

    def decompile_via_pyghidra(self, binary_path):
        """Decompile using PyGhidra if available"""
        if not self.try_pyghidra():
            return {"error": "pyghidra not installed"}

        try:
            import pyghidra
            pyghidra.start()
            with pyghidra.open_program(binary_path) as api:
                program = api.getCurrentProgram()
                # Iterate functions
                functions = []
                fm = program.getFunctionManager()
                for f in fm.getFunctions(True):
                    functions.append({
                        "name": f.getName(),
                        "addr": hex(f.getEntryPoint().getOffset()),
                    })
                return {"functions": functions}
        except Exception as e:
            return {"error": str(e)}

    def decompile_via_headless(self, binary_path, output_dir=None):
        """Fallback: use headless script"""
        if not self.ghidra_home:
            return {"error": "Ghidra not found"}

        import subprocess
        output_dir = Path(output_dir) if output_dir else DXG_ROOT / "decompiled"
        output_dir.mkdir(parents=True, exist_ok=True)

        # Find analyzeHeadless
        headless = None
        for name in ["analyzeHeadless.bat", "analyzeHeadless"]:
            h = self.ghidra_home / "support" / name
            if h.exists():
                headless = h
                break

        if not headless:
            return {"error": "analyzeHeadless not found"}

        # Create project
        project_dir = output_dir / "_ghidra_proj"
        project_dir.mkdir(exist_ok=True)

        # Ensure export script exists
        scripts_dir = self.ghidra_home / "Ghidra" / "Features" / "Base" / "ghidra_scripts"
        custom_scripts = APP_DATA / "ghidra_scripts"
        custom_scripts.mkdir(parents=True, exist_ok=True)
        self._ensure_export_script(custom_scripts)

        cmd = [
            str(headless),
            str(project_dir), "DXGProject",
            "-import", str(binary_path),
            "-scriptPath", str(custom_scripts),
            "-postScript", "ExportDecompiled.java", str(output_dir),
            "-deleteProject",
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
            return {
                "stdout": result.stdout[-5000:],
                "stderr": result.stderr[-5000:],
                "output_dir": str(output_dir),
                "returncode": result.returncode,
            }
        except subprocess.TimeoutExpired:
            return {"error": "Ghidra timed out"}

    def _ensure_export_script(self, scripts_dir):
        script_path = scripts_dir / "ExportDecompiled.java"
        if script_path.exists():
            return
        script_path.write_text('''
// Ghidra headless script - Export decompiled C
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.util.task.ConsoleTaskMonitor;
import java.io.*;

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
                        w.write("// " + f.getName() + " @ " + f.getEntryPoint() + "\\n");
                        w.write(code);
                    }
                }
            } catch (Exception e) {}
            count++;
        }
        println("Exported " + count + " functions");
    }
}
''', encoding="utf-8")

    def status(self):
        return {
            "ghidra_home": str(self.ghidra_home) if self.ghidra_home else None,
            "available": self.is_available(),
            "pyghidra": self.try_pyghidra(),
        }
