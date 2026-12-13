"""
Extension System - Allow users to add custom extensions
"""
import importlib.util
import sys
from pathlib import Path
import json

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class ExtensionSystem:
    """Load and manage user extensions"""

    def __init__(self):
        self.ext_dir = DXG_ROOT / "extensions"
        self.ext_dir.mkdir(parents=True, exist_ok=True)
        self.loaded = {}  # name -> module
        self.registry = {}  # command -> handler

    def discover(self):
        """Find all extension .py files"""
        exts = []
        for f in self.ext_dir.glob("*.py"):
            if f.name.startswith("_"):
                continue
            exts.append(f)
        return exts

    def load(self, path):
        """Load a single extension"""
        path = Path(path)
        if not path.exists():
            return {"error": f"Not found: {path}"}

        name = path.stem
        try:
            spec = importlib.util.spec_from_file_location(f"dxg_ext_{name}", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            self.loaded[name] = module

            # Register commands if the extension has a `register` function
            if hasattr(module, "register"):
                try:
                    registry = module.register()
                    if isinstance(registry, dict):
                        for cmd, handler in registry.items():
                            self.registry[cmd] = handler
                except Exception as e:
                    return {"error": f"register() failed: {e}"}

            return {"status": "loaded", "name": name}
        except Exception as e:
            return {"error": f"{name}: {e}"}

    def load_all(self):
        """Load all extensions"""
        results = []
        for f in self.discover():
            r = self.load(f)
            results.append(r)
        return results

    def execute(self, cmd, *args, **kwargs):
        """Execute a registered extension command"""
        if cmd not in self.registry:
            return {"error": f"Not registered: {cmd}"}
        try:
            return self.registry[cmd](*args, **kwargs)
        except Exception as e:
            return {"error": str(e)}

    def create_example(self):
        """Create an example extension"""
        example = '''"""
DXG Extension Example
Place this file in DXG/extensions/
"""

def register():
    """Return a dict of command -> handler"""
    return {
        "my_command": handle_my_command,
        "hello": handle_hello,
    }


def handle_my_command(dxg, *args):
    """Custom command"""
    print(f"Called with args: {args}")
    return {"status": "ok"}


def handle_hello(dxg, *args):
    """Say hello"""
    name = args[0] if args else "World"
    print(f"Hello, {name}!")
    return {"msg": f"Hello, {name}"}
'''
        example_path = self.ext_dir / "example_extension.py"
        example_path.write_text(example, encoding="utf-8")
        return example_path

    def list_all(self):
        return {
            "available": [f.name for f in self.discover()],
            "loaded": list(self.loaded.keys()),
            "registered_commands": list(self.registry.keys()),
        }
