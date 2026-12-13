========================================
  IDA Pro 9.4 Extensions (.py, .dll)
========================================

Place your extensions here.

Supported formats:
  • .py   — Python scripts (recommended)
  • .java — Java source (reference only)
  • .dll  — Native plugins (Windows only)

How it works:
  DXG provides API shims for IDA Pro, Ghidra,
  Binary Ninja, and Cutter. This means simple
  scripts that use common APIs (idc, idaapi,
  idautils, etc.) will work automatically.

Example IDA script to try:
  ---------
  import idc
  import idaapi
  
  def main():
      ea = idc.here()
      print(f"Current address: {hex(ea)}")
  
  main()
  ---------

To import extensions:
  1. Open DXG
  2. Menu → Options → Import Extensions
  3. Select "IDA Pro 9.4" (or Ghidra, etc.)
  4. Click "Import File(s)..."

© 2026 — GameReaper DXG
