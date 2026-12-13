═══════════════════════════════════════════════════════════
  DXG PRO — Windows Setup Guide
═══════════════════════════════════════════════════════════

BEFORE YOU START:
  ✓ Python 3.11 recommended
    Download: https://www.python.org/downloads/release/python-3119/
    During install: CHECK "Add Python to PATH"
  ✓ Place this folder at: C:\DXG\

STEP 1: INSTALL BASE PACKAGES
  • Right-click install.bat → Run as Administrator
  • Wait 30-60 seconds (100% offline)

STEP 2: INSTALL PYSIDE6
  • Right-click install_pyside.bat → Run as Administrator
  • Wait 1-2 minutes

STEP 3: VERIFY
  • Open CMD as Admin:
    cd /d C:\DXG
    python dxg_loader.py
  • Should print: "Total commands: 89"

STEP 4: BUILD DXG.EXE (optional but recommended)
  • Right-click build_exe.bat → Run as Administrator
  • Wait 5-15 minutes
  • Result: dist\DXG\DXG.exe + DXG_Portable\

STEP 5: BUILD LICENSE GENERATOR
  • Right-click build_license_gen.bat → Run as Administrator
  • Result: LicenseGenerator.exe

STEP 6: RUN DXG
  • Double-click: DXG_Portable\DXG.exe
  • Or: run_gui_pro.vbs

ACTIVATION:
  When DXG starts:
    • Click "Skip & Use Full PRO Access"
    • OR enter: 1, 2, 3, or 4
    • OR enter: DXG-PRO-2026-FOREVER-FULL

  All methods give full PRO access forever.

TROUBLESHOOTING:

  Q: "ERROR: Script file 'generator.py' does not exist"
  A: The license_gen\generator.py file is missing.
     Re-run DXG_prepare.sh on Termux.

  Q: "ModuleNotFoundError: No module named 'PySide6'"
  A: Run install_pyside.bat first.

  Q: Python 3.12 error with cp311 wheels
  A: install.bat skips incompatible wheels automatically.
     Use install_pyside.bat for PySide6.

  Q: Build failed
  A: Check you have:
     • Python 3.11 or 3.12
     • PyInstaller installed
     • PySide6 installed
     • 2 GB free disk space

LOCATION:
  C:\DXG\dist\DXG\DXG.exe       ← Main program
  C:\DXG\LicenseGenerator.exe   ← License generator
  C:\DXG\DXG_Portable\          ← Distribution folder

© 2026 — miui (Discord: miui.1)
═══════════════════════════════════════════════════════════
