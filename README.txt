═══════════════════════════════════════════════════════════
  GameReaper DXG v24 — Complete Package
═══════════════════════════════════════════════════════════

CONTENTS:
  install.bat         → Install base packages (119 wheels)
  install_pyside.bat  → Install PySide6 (IDA-style GUI)
  build_exe.bat       → Build DXG.exe (--onedir, works!)
  run_gui_pro.bat     → Run IDA-style GUI
  run_gui_pro.vbs     → Run without console window
  distribute.bat      → Verify all folders

  launch_gui_pro.py   → Main GUI entry point
  dxg_loader.py       → Loads all 89 DXG commands
  greaper.py          → TUI entry point

  src/                → All Python source
    gui_pro/          → IDA Pro-style GUI
      welcome_wizard.py     (2 choices at start)
      workflow_engine.py    (manages workflows)
      main_window.py        (IDA-style layout)
      menu_bar.py           (12 menus)
      toolbar.py            (icons)
      navigation_bar.py     (Address/Function/Search)
      command_bar.py        (bottom command input)
      status_bar.py         (status display)
      settings_dialog.py    (Settings)
      plugins_dialog.py     (Plugins manager)
      import_dialog.py      (Import from IDA/Ghidra)
      panels/
        functions_panel.py  (left)
        disasm_panel.py     (center-top)
        decompiled_panel.py (center-bottom)
        hex_panel.py        (bottom-tab)
        strings_panel.py    (bottom-tab)
        symbols_panel.py    (bottom-tab)
        output_panel.py     (bottom-tab)
        script_panel.py     (bottom-tab)
      ida_api/              (IDA Pro 9.4 API)
        idc.py, idaapi.py, idautils.py,
        ida_bytes.py, ida_funcs.py, ida_name.py,
        ida_kernwin.py, ida_lines.py, ida_segment.py,
        ida_ida.py, ida_idaapi.py
      scripting/            (Script engine)
        script_engine.py
        script_library.py
      script_understanding/ (Understands scripts)
        parser.py
        auto_executor.py
      live_analysis/        (Live gameplay)
        desktop_export.py   (Saves to Desktop)

  wheels/             → 119+ wheels (offline)
  app/                → Config + data
  tools/              → External tools
  output/             → Analysis output
  logs/               → Logs

═══════════════════════════════════════════════════════════
  USAGE ON WINDOWS
═══════════════════════════════════════════════════════════

1. Copy this entire DXG\ folder to C:\DXG\

2. Open cmd as Administrator:
   - Start → cmd → Right-click → Run as admin
   - cd /d C:\DXG

3. Install:
   install.bat
   install_pyside.bat

4. Run:
   Double-click run_gui_pro.vbs

5. Build EXE (optional):
   build_exe.bat

═══════════════════════════════════════════════════════════
  FIRST RUN
═══════════════════════════════════════════════════════════

When DXG starts, you'll see the Welcome Wizard:

┌─────────────────────────────────────────┐
│  What do you want to do?                │
├──────────────────┬──────────────────────┤
│  🔬 Real RE      │  🎮 Live Analysis   │
│  Static          │  Play + Extract     │
│                  │                     │
│  Open EXE        │  Launch Game        │
│  Analyze         │  Hook Live          │
│  Decompile       │  Record Clicks      │
│  Generate src    │  Save to Desktop    │
└──────────────────┴──────────────────────┘

Choose:
  🔬 → Static (real reverse engineering)
  🎮 → Live (play + auto extract)

Both will save to Desktop\DXG_<game>_<timestamp>\

═══════════════════════════════════════════════════════════
  IDA PRO LAYOUT
═══════════════════════════════════════════════════════════

Menu Bar        → 12 menus (File, Edit, View, Navigate, ...)
Toolbar         → Icons (Open, Launch, Scan, ...)
Navigation Bar  → Address + Function dropdown + Search
Left Panel      → Functions tree
Center Top      → Disassembly
Center Bottom   → Decompiled C
Bottom Tabs     → Strings | Hex | Symbols | Output | Scripts
Command Bar     → : goto / find / help
Status Bar      → Status + PID + counts

Docking:
  - Drag any panel to any edge
  - Double-click title to float
  - Right-click title for options
  - Layout is saved automatically

═══════════════════════════════════════════════════════════
  SCRIPTING
═══════════════════════════════════════════════════════════

Supports Python scripts with FULL IDA Pro API:

  import idc
  import idaapi
  import idautils

  ea = idc.here()
  print(f"At 0x{ea:x}")

Available modules:
  idc, idaapi, idautils, ida_bytes, ida_funcs,
  ida_name, ida_kernwin, ida_lines, ida_segment,
  ida_ida, ida_idaapi

Script panel:
  - Bottom tab "Scripts"
  - Run (F5)
  - Save (Ctrl+S)
  - Built-in library (8+ scripts)
  - Output shows below

═══════════════════════════════════════════════════════════
  © 2026 — GameReaper DXG
═══════════════════════════════════════════════════════════
