"""
Script IDE - Built-in Python script editor for DXG
"""
import io
import sys
import traceback
from pathlib import Path
import sys as _sys

_sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import APP_DATA


class ScriptIDE:
    """Mini-IDE for writing DXG scripts"""

    def __init__(self, dxg_instance=None):
        self.dxg = dxg_instance
        self.scripts_dir = APP_DATA / "scripts"
        self.scripts_dir.mkdir(parents=True, exist_ok=True)

    def list_scripts(self):
        return [f.name for f in self.scripts_dir.glob("*.py")]

    def new_script(self, name):
        path = self.scripts_dir / f"{name}.py"
        if path.exists():
            return {"error": "Script exists"}
        template = '''"""
DXG Script: ''' + name + '''
Access: dxg, scanner, frida, console
"""

# Example: read memory
# data = dxg.scanner.read(0x401000, 64)
# print(data.hex())

# Your code here:
print("Hello from ''' + name + '''!")
'''
        path.write_text(template, encoding="utf-8")
        return {"created": str(path)}

    def edit_script(self, name, new_content):
        path = self.scripts_dir / f"{name}.py"
        if not path.exists():
            return {"error": "Not found"}
        path.write_text(new_content, encoding="utf-8")
        return {"saved": str(path)}

    def run_script(self, name):
        path = self.scripts_dir / f"{name}.py"
        if not path.exists():
            return {"status": "error", "error": "Not found"}

        code = path.read_text(encoding="utf-8")

        # Setup namespace
        ns = {
            "dxg": self.dxg,
            "scanner": getattr(self.dxg, "scanner", None) if self.dxg else None,
            "frida": getattr(self.dxg, "frida", None) if self.dxg else None,
            "__name__": "__script__",
        }

        # Capture output
        stdout = io.StringIO()
        old_stdout = sys.stdout
        sys.stdout = stdout

        try:
            exec(compile(code, str(path), "exec"), ns)
            output = stdout.getvalue()
            result = {"status": "ok", "output": output}
        except Exception:
            output = stdout.getvalue()
            result = {
                "status": "error",
                "output": output,
                "traceback": traceback.format_exc(),
            }
        finally:
            sys.stdout = old_stdout

        return result

    def delete_script(self, name):
        path = self.scripts_dir / f"{name}.py"
        if path.exists():
            path.unlink()
            return {"deleted": name}
        return {"error": "Not found"}

    def templates(self):
        return {
            "read_memory": '''
addr = 0x401000
size = 64
data = scanner.read(addr, size)
print(f"Read {len(data)} bytes from {hex(addr)}")
for i in range(0, len(data), 16):
    chunk = data[i:i+16]
    hx = " ".join(f"{b:02x}" for b in chunk)
    asc = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
    print(f"{addr+i:08x}  {hx:<48}  {asc}")
''',
            "scan_pattern": '''
pattern = "48 8B 05 ?? ?? ?? ??"
from core.sigmatch import SignatureMatcher
sm = SignatureMatcher()
hits = sm.scan(scanner, pattern)
print(f"Found {len(hits)} hits")
for h in hits[:10]:
    print(f"  {h['addr']:x}  {h['region']}")
''',
            "list_regions": '''
regions = scanner.list_regions()
print(f"Total regions: {len(regions)}")
for r in regions[:30]:
    print(f"  {r['start']:016x}  {r['size']:>10}  {r['perms']}  {r['path'][:50]}")
''',
            "hook_frida": '''
if frida and frida.session:
    frida.load_hook("source_extractor.js", {"MODULE": dxg.proc_name, "ADDRESS": ""})
    print("Hook active")
else:
    print("Frida not attached")
''',
        }
