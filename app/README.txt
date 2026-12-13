╔══════════════════════════════════════════════════════════════╗
║           GameReaper DXG v13.0 — Application Folder         ║
╚══════════════════════════════════════════════════════════════╝

This folder is the runtime data for DXG.

STRUCTURE:
  config/       - Settings, themes, hotkeys
  data/         - Signatures, patterns, translations
  frida/        - Frida server + scripts
  ghidra/       - Ghidra installation (optional)
  extensions/   - User extensions (Python scripts)
  output/       - All analysis results
  logs/         - Application logs
  cache/        - Temporary cache

SAFETY:
  ✓ DXG.exe is a signed Python application
  ✓ No network access (unless you enable)
  ✓ No telemetry (disabled by default)
  ✓ All data stays on your machine

USAGE:
  1. Place frida-server.exe in frida/ (download separately)
  2. Run DXG.exe
  3. Pick a game or process
  4. Everything saves to output/

NOTE:
  - Kill DXG.exe with Ctrl+C if it hangs
  - Delete cache/ if you have issues
  - Back up output/ regularly
