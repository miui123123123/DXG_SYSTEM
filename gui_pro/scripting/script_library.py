"""
Script Library - Ready-made IDA Pro scripts
"""


SCRIPTS = {
    "Hello World": '''"""
Hello World - Test script
"""
import idc
import idaapi

ea = idc.here()
print(f"Current address: 0x{ea:x}")
print(f"Function: {idc.get_func_name(ea)}")
print("Hello from DXG!")
''',

    "List Functions": '''"""
List all functions in current process
"""
import idautils

count = 0
for ea in idautils.Functions():
    name = idc.get_func_name(ea)
    print(f"0x{ea:x}  {name}")
    count += 1

print(f"Total: {count} functions")
''',

    "List Strings": '''rrr"""
List all strings in memory
"""
import idautils

strings = idautils.Strings()
strings.setup(strtypes=[0], minlen=6)

count = 0
for s in strings:
    print(f"0x{s.ea:x}  {str(s)[:80]}")
    count += 1
    if count >= 100:
        print("... (limit reached)")
        break

print(f"Found {count} strings")
''',

    "Disassemble Function": '''"""
Disassemble function at current address
"""
import idc

ea = idc.here()
func_ea = idc.get_func(ea)

if func_ea != idc.BADADDR:
    print(f"Function: {idc.get_func_name(func_ea)} @ 0x{func_ea:x}")
    print()
    
    cur = func_ea
    for i in range(30):
        line = idc.generate_disasm_line(cur, 0)
        print(f"  {line}")
        cur = idc.next_head(cur)
        if cur == idc.BADADDR:
            break
else:
    print(f"No function at 0x{ea:x}")
''',

    "Search Byte Pattern": '''rrr"""
Search for byte pattern (AOB scan)
Example: 48 8B 05 ?? ?? ?? ??
"""
import idc

pattern = "48 8B 05"
print(f"Searching for: {pattern}")

# Parse pattern
parts = pattern.split()
needle = bytes(int(p, 16) for p in parts if p != "??")

# Scan
from dxg_loader import load_dxg
scanner = dxg.scanner if hasattr(dxg, 'scanner') else None
if not scanner:
    print("No process attached")
else:
    hits = 0
    for region in scanner.list_regions(max_size=16*1024*1024)[:20]:
        try:
            data = scanner.read(region["start"], region["size"])
            idx = 0
            while True:
                idx = data.find(needle, idx)
                if idx < 0:
                    break
                print(f"  0x{region['start']+idx:x}")
                idx += 1
                hits += 1
                if hits >= 20:
                    break
            if hits >= 20:
                break
        except Exception:
            pass
    print(f"Total hits: {hits}")
''',

    "Rename Function": '''"""
Rename function at current address
"""
import idc
import ida_name

ea = idc.here()
func_ea = idc.get_func(ea)

if func_ea != idc.BADADDR:
    old_name = idc.get_func_name(func_ea)
    new_name = f"my_func_{func_ea:x}"
    
    if ida_name.set_name(func_ea, new_name):
        print(f"✓ Renamed: {old_name} → {new_name}")
    else:
        print("Rename failed")
else:
    print(f"No function at 0x{ea:x}")
''',

    "Dump Memory": '''"""
Dump memory at current address
"""
import idc

ea = idc.here()
size = 256

print(f"Dumping 0x{ea:x} - 0x{ea+size:x}")
print()

data = idc.get_bytes(ea, size)
if not data:
    print("Cannot read memory")
else:
    for i in range(0, len(data), 16):
        chunk = data[i:i+16]
        hex_part = " ".join(f"{b:02x}" for b in chunk)
        ascii_part = "".join(chr(b) if 32 <= b < 127 else "." for b in chunk)
        print(f"  {ea+i:016x}  {hex_part:<48}  {ascii_part}")
''',

    "Find Cross-References": '''"""
Find all cross-references to a function
"""
import idc
import idautils

ea = idc.here()
func_ea = idc.get_func(ea)

if func_ea == idc.BADADDR:
    print("No function here")
else:
    print(f"XRefs to {idc.get_func_name(func_ea)} @ 0x{func_ea:x}")
    
    refs = list(idautils.CodeRefsTo(func_ea, 0))
    if not refs:
        print("  (no references found)")
    else:
        for ref in refs:
            print(f"  0x{ref:x}  in {idc.get_func_name(ref)}")
''',

    "Analyze Strings": '''r"""
Analyze strings and find patterns
"""
import re
import idc
import idautils

strings = idautils.Strings()
strings.setup(strtypes=[0], minlen=6)

# Patterns
patterns = {
    "URLs": rrr"https?://[^\s]+",
    "Emails": r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}",
    "IPs": r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}",
    "Paths": r"[A-Z]:\\\\[^\s]+",
    "Config": r"\.(ini|cfg|conf|json|xml)",
}

found = {k: [] for k in patterns}

for s in strings:
    text = str(s)
    for name, pattern in patterns.items():
        if re.search(pattern, text, re.IGNORECASE):
            found[name].append((s.ea, text[:100]))

print("Pattern Analysis:")
for name, items in found.items():
    print(f"\\n{name}: {len(items)} found")
    for ea, text in items[:5]:
        print(f"  0x{ea:x}  {text}")
''',

    "Export to JSON": '''"""
Export analysis to JSON file
"""
import json
import idc
import idautils
from pathlib import Path

output = {
    "functions": [],
    "strings": [],
}

# Functions
for ea in idautils.Functions():
    output["functions"].append({
        "addr": hex(ea),
        "name": idc.get_func_name(ea),
    })

# Strings
strings = idautils.Strings()
strings.setup(strtypes=[0], minlen=8)
for s in strings:
    output["strings"].append({
        "addr": hex(s.ea),
        "value": str(s)[:200],
    })

# Save
out_path = Path("script_output.json")
out_path.write_text(json.dumps(output, indent=2), encoding="utf-8")

print(f"✓ Exported {len(output['functions'])} functions")
print(f"✓ Exported {len(output['strings'])} strings")
print(f"→ {out_path}")
''',
}


def get_script_names():
    return list(SCRIPTS.keys())


def get_script(name):
    return SCRIPTS.get(name, "")


def get_all():
    return dict(SCRIPTS)
