"""
Multi-Source Extension Loader
يدعم: DXG native, IDA Pro 9.4, Ghidra, Binary Ninja, Cutter
"""
import sys
import io
import importlib.util
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr

ROOT = Path(__file__).resolve().parent.parent.parent


class ExtensionLoader:
    """Load extensions from multiple sources"""

    SOURCES = {
        "dxg": {
            "dir": ROOT / "app" / "extensions" / "dxg",
            "patterns": ["*.py"],
            "api": "dxg",
        },
        "ida": {
            "dir": ROOT / "app" / "extensions" / "ida",
            "patterns": ["*.py"],
            "api": "ida",
        },
        "ghidra": {
            "dir": ROOT / "app" / "extensions" / "ghidra",
            "patterns": ["*.py", "*.java"],
            "api": "ghidra",
        },
        "binja": {
            "dir": ROOT / "app" / "extensions" / "binja",
            "patterns": ["*.py"],
            "api": "binaryninja",
        },
        "cutter": {
            "dir": ROOT / "app" / "extensions" / "cutter",
            "patterns": ["*.py"],
            "api": "cutter",
        },
        "external": {
            "dir": ROOT / "app" / "extensions" / "external",
            "patterns": ["*.py", "*.java"],
            "api": "external",
        },
    }

    def __init__(self, dxg_instance=None):
        self.dxg = dxg_instance
        self.loaded = []
        self.failed = []
        self._ensure_dirs()

    def _ensure_dirs(self):
        """Create extension directories"""
        for source, config in self.SOURCES.items():
            config["dir"].mkdir(parents=True, exist_ok=True)

    def install_api_shims(self):
        """Install API shims for IDA, Ghidra, Binary Ninja"""
        # IDA Pro 9.4 shim
        if "idc" not in sys.modules:
            sys.modules["idc"] = self._make_ida_shim()
        if "idaapi" not in sys.modules:
            sys.modules["idaapi"] = self._make_ida_shim()
        if "idautils" not in sys.modules:
            sys.modules["idautils"] = self._make_ida_shim()
        if "ida_bytes" not in sys.modules:
            sys.modules["ida_bytes"] = self._make_ida_shim()
        if "ida_funcs" not in sys.modules:
            sys.modules["ida_funcs"] = self._make_ida_shim()
        if "ida_name" not in sys.modules:
            sys.modules["ida_name"] = self._make_ida_shim()
        if "ida_kernwin" not in sys.modules:
            sys.modules["ida_kernwin"] = self._make_ida_shim()
        if "ida_ida" not in sys.modules:
            sys.modules["ida_ida"] = self._make_ida_shim()
        if "ida_lines" not in sys.modules:
            sys.modules["ida_lines"] = self._make_ida_shim()

    def _make_ida_shim(self):
        """Create IDA Pro API shim module"""
        from types import ModuleType

        mod = ModuleType("ida_shim")

        # Common IDA APIs
        mod.BADADDR = 0xFFFFFFFFFFFFFFFF
        mod.get_func_name = lambda ea: f"sub_{ea:x}"
        mod.get_name = lambda ea: f"sub_{ea:x}"
        mod.set_name = lambda ea, name, flags=0: True
        mod.get_bytes = lambda ea, size: self._read_mem(ea, size)
        mod.get_byte = lambda ea: self._read_mem(ea, 1)[0] if self._read_mem(ea, 1) else 0
        mod.get_dword = lambda ea: int.from_bytes(self._read_mem(ea, 4), "little")
        mod.get_qword = lambda ea: int.from_bytes(self._read_mem(ea, 8), "little")
        mod.get_strlit_contents = lambda ea, length=-1, strtype=0: self._read_str(ea, length)
        mod.jumpto = lambda ea: None
        mod.demangle_name = lambda name, flags=0: None
        mod.get_func_attr = lambda ea, attr: None
        mod.generate_disasm_line = lambda ea, flags=0: f"0x{ea:x}: ???"
        mod.get_segm_attr = lambda ea, attr: None
        mod.get_segm_name = lambda ea: "text"

        # Classes
        class Function:
            def __init__(self, start_ea=0, end_ea=0):
                self.start_ea = start_ea
                self.end_ea = end_ea

        mod.func_t = Function

        # ida_funcs
        mod.get_func = lambda ea: Function(ea, ea + 0x1000)

        # Strings
        class Strings:
            def __init__(self):
                self._strings = []
            def setup(self, strtypes=[0]):
                pass
            def __iter__(self):
                return iter(self._strings)

        mod.Strings = Strings

        # Names
        mod.Names = lambda: []

        return mod

    def _read_mem(self, ea, size):
        """Read from DXG scanner"""
        if not self.dxg or not getattr(self.dxg, "scanner", None):
            return b"\x00" * size
        try:
            return self.dxg.scanner.read(ea, size)
        except Exception:
            return b"\x00" * size

    def _read_str(self, ea, length=-1):
        """Read string from memory"""
        data = self._read_mem(ea, length if length > 0 else 256)
        try:
            end = data.find(b"\x00")
            if end > 0:
                data = data[:end]
            return data.decode("utf-8", "ignore")
        except Exception:
            return ""

    # ============================================
    # LOAD EXTENSIONS
    # ============================================
    def discover_all(self):
        """Discover all extensions from all sources"""
        results = {}

        for source, config in self.SOURCES.items():
            files = []
            for pattern in config["patterns"]:
                files.extend(config["dir"].glob(pattern))
            results[source] = sorted(files)

        return results

    def load_source(self, source_name):
        """Load extensions from a specific source"""
        if source_name not in self.SOURCES:
            return {"error": f"Unknown source: {source_name}"}

        config = self.SOURCES[source_name]
        files = []
        for pattern in config["patterns"]:
            files.extend(config["dir"].glob(pattern))

        loaded = []
        failed = []

        for f in sorted(files):
            try:
                if f.suffix == ".py":
                    self._load_python(f, source_name)
                    loaded.append(f.name)
                elif f.suffix == ".java":
                    # Java files can't be loaded directly
                    # but we can read them for reference
                    loaded.append(f.name + " (reference only)")
            except Exception as e:
                failed.append((f.name, str(e)[:80]))

        return {"loaded": loaded, "failed": failed}

    def load_all(self):
        """Load all extensions from all sources"""
        self.install_api_shims()

        all_loaded = {}
        all_failed = []

        for source_name in self.SOURCES:
            result = self.load_source(source_name)
            all_loaded[source_name] = result.get("loaded", [])
            all_failed.extend(result.get("failed", []))

        self.loaded = all_loaded
        self.failed = all_failed

        return all_loaded, all_failed

    def _load_python(self, path, source_name):
        """Load a Python extension"""
        module_name = f"ext_{source_name}_{path.stem}"

        spec = importlib.util.spec_from_file_location(module_name, path)
        module = importlib.util.module_from_spec(spec)

        # Provide dxg reference
        module.dxg = self.dxg

        with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
            spec.loader.exec_module(module)

        # Call register() if exists
        if hasattr(module, "register"):
            module.register()

        return module

    def stats(self):
        """Get stats"""
        total = 0
        for source, files in self.loaded.items():
            total += len(files)

        return {
            "sources": len(self.SOURCES),
            "total_loaded": total,
            "by_source": {k: len(v) for k, v in self.loaded.items()},
            "failed": len(self.failed),
        }


# ============================================
# SINGLETON
# ============================================
_loader = None


def get_loader(dxg_instance=None):
    """Get or create singleton loader"""
    global _loader
    if _loader is None:
        _loader = ExtensionLoader(dxg_instance)
    elif dxg_instance and _loader.dxg is None:
        _loader.dxg = dxg_instance
    return _loader
