"""
Scripting Engine - IDA/Cheat Engine style automation
Supports Python scripts that access the DXG API
"""
import io
import sys
import traceback
from pathlib import Path


class ScriptEngine:
    """Run Python scripts with access to DXG APIs"""

    def __init__(self, dxg_instance=None):
        self.dxg = dxg_instance
        self.namespace = {}
        self.history = []

    def _setup_namespace(self):
        """Give scripts access to useful APIs"""
        ns = {
            "dxg": self.dxg,
            "scanner": getattr(self.dxg, "scanner", None),
            "frida": getattr(self.dxg, "frida", None),
            "console": None,
        }
        try:
            from rich.console import Console
            ns["console"] = Console()
        except Exception:
            pass
        return ns

    def run(self, code, filename="<script>"):
        """Run a Python script string"""
        ns = self._setup_namespace()
        ns["__name__"] = "__dxg_script__"

        stdout = io.StringIO()
        old_stdout = sys.stdout
        sys.stdout = stdout

        try:
            exec(compile(code, filename, "exec"), ns)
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

        self.history.append({"code": code, "result": result})
        return result

    def run_file(self, path):
        """Run a Python script from a file"""
        path = Path(path)
        code = path.read_text(encoding="utf-8")
        return self.run(code, filename=str(path))

    def example_scripts(self):
        """Return a dict of example scripts"""
        return {
            "scan_for_bytes": '''
# Scan for a byte pattern across all regions
from core.sigmatch import SignatureMatcher
sm = SignatureMatcher()
pat = "48 8B 05 ?? ?? ?? ??"
hits = sm.scan(scanner, pat)
print(f"Found {len(hits)} hits for {pat}")
for h in hits[:10]:
    print(f"  {h['addr']:x} in {h['region']}")
''',
            "dump_function": '''
# Dump 200 bytes at a specific address
addr = 0x401000
data = scanner.read(addr, 200)
print(data.hex())
''',
            "list_modules": '''
# List all loaded modules
for region in scanner.list_regions()[:30]:
    print(f"{region['start']:016x}  {region['path']}")
''',
            "find_strings": '''
# Find all strings in memory
import re
for region in scanner.list_regions()[:20]:
    data = scanner.read(region["start"], min(region["size"], 1024*1024))
    for m in re.finditer(rb"[\\x20-\\x7E]{8,80}", data):
        print(m.group().decode("ascii", "ignore"))
''',
            "frida_hook_all": '''
# Hook all functions in a module
if frida and frida.session:
    module = dxg.proc_name
    frida.load_hook("source_extractor.js", {"MODULE": module, "ADDRESS": ""})
    print("Hooks active")
''',
            "hex_dump": '''
# Hex dump memory
def hexdump(data, base=0):
    for i in range(0, len(data), 16):
        chunk = data[i:i+16]
        hx = " ".join(f"{b:02x}" for b in chunk)
        asc = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        print(f"{base+i:08x}  {hx:<48}  {asc}")
addr = 0x401000
hexdump(scanner.read(addr, 256), addr)
''',
        }
