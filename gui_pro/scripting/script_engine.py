"""
Script Engine - Run IDA Pro / Ghidra / custom scripts
"""
import sys
import io
import traceback
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr
from types import ModuleType

ROOT = Path(__file__).resolve().parent.parent.parent.parent


class ScriptEngine:
    """Execute scripts with IDA Pro 9.4 API compatibility"""

    def __init__(self, dxg_instance=None):
        self.dxg = dxg_instance
        self.last_result = None
        self.output_lines = []

        # Install IDA API shims
        self._install_ida_api()

    def _install_ida_api(self):
        """Install IDA API modules into sys.modules"""
        api_dir = ROOT / "src" / "gui_pro" / "ida_api"
        if str(api_dir) not in sys.path:
            sys.path.insert(0, str(api_dir))

        # Set context
        try:
            import ida_api
            if self.dxg:
                ida_api.CONTEXT.set_dxg(self.dxg)
                # Attach GUI window
                if hasattr(self.dxg, "_gui_window"):
                    ida_api.CONTEXT.dxg._gui_window = self.dxg._gui_window
        except Exception as e:
            print(f"[ScriptEngine] IDA API: {e}")

    def set_dxg(self, dxg_instance):
        """Update DXG instance"""
        self.dxg = dxg_instance
        try:
            import ida_api
            ida_api.CONTEXT.set_dxg(dxg_instance)
        except Exception:
            pass

    def run_script(self, code, filename="<script>"):
        """Execute script code"""
        self.output_lines = []
        self.last_result = None

        # Capture stdout
        stdout = io.StringIO()
        old_stdout = sys.stdout
        sys.stdout = stdout

        try:
            # Prepare namespace
            ns = self._prepare_namespace()

            # Compile and execute
            compiled = compile(code, filename, "exec")
            exec(compiled, ns)

            output = stdout.getvalue()
            self.output_lines = output.split("\n")

            result = {
                "status": "success",
                "output": output,
                "error": None,
            }

        except Exception as e:
            output = stdout.getvalue()
            self.output_lines = output.split("\n")
            tb = traceback.format_exc()

            result = {
                "status": "error",
                "output": output,
                "error": str(e),
                "traceback": tb,
            }

        finally:
            sys.stdout = old_stdout

        # Send to GUI
        if self.dxg and hasattr(self.dxg, "_gui_window"):
            for line in self.output_lines:
                if line.strip():
                    self.dxg._gui_window.log(f"  {line}")

            if result["status"] == "error":
                self.dxg._gui_window.log(f"[X] {result['error']}")

        self.last_result = result
        return result

    def run_file(self, path):
        """Run script file"""
        path = Path(path)
        if not path.exists():
            return {"status": "error", "error": f"Not found: {path}"}

        code = path.read_text(encoding="utf-8", errors="ignore")
        return self.run_script(code, str(path))

    def _prepare_namespace(self):
        """Prepare execution namespace with all APIs"""
        ns = {
            "__name__": "__script__",
            "__builtins__": __builtins__,
            "dxg": self.dxg,
        }

        # Try to import IDA modules
        try:
            import idc
            ns["idc"] = idc
        except ImportError:
            pass

        try:
            import idaapi
            ns["idaapi"] = idaapi
        except ImportError:
            pass

        try:
            import idautils
            ns["idautils"] = idautils
        except ImportError:
            pass

        try:
            import ida_bytes
            ns["ida_bytes"] = ida_bytes
        except ImportError:
            pass

        try:
            import ida_funcs
            ns["ida_funcs"] = ida_funcs
        except ImportError:
            pass

        try:
            import ida_name
            ns["ida_name"] = ida_name
        except ImportError:
            pass

        try:
            import ida_kernwin
            ns["ida_kernwin"] = ida_kernwin
        except ImportError:
            pass

        try:
            import ida_lines
            ns["ida_lines"] = ida_lines
        except ImportError:
            pass

        try:
            import ida_segment
            ns["ida_segment"] = ida_segment
        except ImportError:
            pass

        try:
            import ida_ida
            ns["ida_ida"] = ida_ida
        except ImportError:
            pass

        try:
            import ida_idaapi
            ns["ida_idaapi"] = ida_idaapi
        except ImportError:
            pass

        return ns
