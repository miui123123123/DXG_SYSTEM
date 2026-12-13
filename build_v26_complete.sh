#!/data/data/com.termux/files/usr/bin/bash
# DXG v26 — Complete Integration + Working EXE

cd /storage/emulated/0/Download/DXG

G="\033[92m"; R="\033[91m"; Y="\033[93m"; C="\033[96m"; B="\033[1m"; D="\033[0m"

echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo -e "${B}  DXG v26 — Complete Integration${D}"
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""

# ============================================
# 1. SMART SCRIPT LINKER
# ============================================
echo -e "${B}[1/9]${D} Building Smart Script Linker..."

cat > src/gui_pro/script_linker.py << 'PYFILE'
"""
Smart Script Linker
Analyzes all scripts and creates dependency graph
Ensures everything is connected
"""
import re
import json
from pathlib import Path
from collections import defaultdict


class ScriptLinker:
    """
    Smart analysis of scripts:
    - Finds imports
    - Finds class definitions
    - Finds function definitions
    - Builds dependency graph
    - Detects orphan scripts
    """

    def __init__(self, base_dir):
        self.base_dir = Path(base_dir)
        self.scripts = {}  # path -> {classes, functions, imports, class_refs}
        self.graph = defaultdict(set)  # path -> {dependencies}
        self.orphans = []

    def analyze_all(self):
        """Analyze all Python scripts"""
        # Find all .py files (excluding cache/tests)
        for py in self.base_dir.rglob("*.py"):
            if "__pycache__" in str(py):
                continue
            if "/clean/" in str(py) or "/tests/" in str(py):
                continue
            self._analyze_file(py)

        # Build dependency graph
        self._build_graph()

        # Find orphans
        self._find_orphans()

        return self.report()

    def _analyze_file(self, path):
        """Analyze one file"""
        try:
            content = path.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return

        info = {
            "path": str(path),
            "name": path.stem,
            "classes": [],
            "functions": [],
            "imports": [],
            "size": len(content),
            "lines": len(content.split("\n")),
        }

        # Find classes
        for m in re.finditer(r"^class\s+(\w+)", content, re.M):
            info["classes"].append(m.group(1))

        # Find top-level functions
        for m in re.finditer(r"^def\s+(\w+)", content, re.M):
            info["functions"].append(m.group(1))

        # Find imports
        for m in re.finditer(r"^(?:from\s+([\w.]+)\s+)?import\s+([^\n]+)", content, re.M):
            if m.group(1):
                info["imports"].append(m.group(1))
            else:
                for imp in m.group(2).split(","):
                    info["imports"].append(imp.strip().split()[0])

        # Find class references (from other files)
        info["class_refs"] = []
        for m in re.finditer(r"\b([A-Z][A-Za-z0-9_]+)\b", content):
            name = m.group(1)
            if name not in info["classes"]:
                info["class_refs"].append(name)

        self.scripts[str(path)] = info

    def _build_graph(self):
        """Build dependency graph"""
        # Map module name to path
        module_map = {}
        for path, info in self.scripts.items():
            module_map[info["name"]] = path

        # Build edges
        for path, info in self.scripts.items():
            for imp in info["imports"]:
                # Check relative imports
                imp_name = imp.split(".")[-1]
                if imp_name in module_map:
                    self.graph[path].add(module_map[imp_name])

    def _find_orphans(self):
        """Find scripts not imported by anyone"""
        # Get all paths that are imported
        imported = set()
        for deps in self.graph.values():
            imported.update(deps)

        # Root scripts that should not be orphan
        roots = {
            "launch_gui_pro.py",
            "greaper.py",
            "dxg_loader.py",
            "__init__.py",
        }

        for path, info in self.scripts.items():
            name = Path(path).name
            if name in roots:
                continue
            if path not in imported and len(info["classes"]) == 0 and len(info["functions"]) < 2:
                self.orphans.append(path)

    def report(self):
        return {
            "total_scripts": len(self.scripts),
            "total_classes": sum(len(i["classes"]) for i in self.scripts.values()),
            "total_functions": sum(len(i["functions"]) for i in self.scripts.values()),
            "total_edges": sum(len(d) for d in self.graph.values()),
            "orphans": self.orphans,
            "scripts": {
                Path(p).name: {
                    "classes": i["classes"],
                    "functions": i["functions"],
                    "imports": i["imports"],
                    "size": i["size"],
                }
                for p, i in self.scripts.items()
            },
        }


if __name__ == "__main__":
    import sys

    base = Path(sys.argv[1]) if len(sys.argv) > 1 else Path.cwd()
    linker = ScriptLinker(base)
    report = linker.analyze_all()

    print(f"Total scripts:    {report['total_scripts']}")
    print(f"Total classes:    {report['total_classes']}")
    print(f"Total functions:  {report['total_functions']}")
    print(f"Total edges:      {report['total_edges']}")
    print()
    print(f"Orphans ({len(report['orphans'])}):")
    for o in report["orphans"]:
        print(f"  {o}")
PYFILE

echo -e "  ${G}✅${D} script_linker.py"

# Run it
python3 src/gui_pro/script_linker.py src/gui_pro 2>&1 | tail -20
echo ""

# ============================================
# 2. ERROR HANDLER — GLOBAL
# ============================================
echo -e "${B}[2/9]${D} Installing global error handler..."

# Add to launch_gui_pro.py
python3 << 'PYEOF'
from pathlib import Path

path = Path("launch_gui_pro.py")
content = path.read_text(encoding="utf-8")

if "install_global_handler" not in content:
    # Add import
    content = content.replace(
        "def main():",
        """def install_handler():
    '''Install global error handler'''
    try:
        from gui_pro.error_handler import install_global_handler
        return install_global_handler()
    except Exception as e:
        print(f"[!] Error handler: {e}")
        return None


def main():"""
    )

    # Call it
    content = content.replace(
        "    # Check PySide6",
        "    # Install error handler\n    install_handler()\n\n    # Check PySide6"
    )

    path.write_text(content, encoding="utf-8")
    print("  ✓ launch_gui_pro.py updated")
else:
    print("  ✓ Already installed")
PYEOF
echo ""

# ============================================
# 3. NAVIGATION BAND — LINK
# ============================================
echo -e "${B}[3/9]${D} Linking Navigation Band..."

python3 << 'PYEOF'
from pathlib import Path

path = Path("src/gui_pro/main_window.py")
content = path.read_text(encoding="utf-8")

# Add nav band to nav bar layout
if "self.nav_band" not in content:
    content = content.replace(
        "        nav_layout.addWidget(self.nav_bar)",
        """        nav_layout.addWidget(self.nav_bar)

        # Navigation Band
        try:
            from .panels.navigation_band import NavigationBand
            self.nav_band = NavigationBand(self)
            self.nav_band.address_clicked.connect(self.navigate_to)
            nav_layout.addWidget(self.nav_band)
        except ImportError:
            self.nav_band = None"""
    )

    # Update refresh_all
    content = content.replace(
        """            self.log(f"✓ {len(syms)} functions, {len(strings)} strings")""",
        """            self.log(f"✓ {len(syms)} functions, {len(strings)} strings")

            # Navigation band
            if self.nav_band and self.dxg.scanner:
                regions = self.dxg.scanner.list_regions()
                self.nav_band.set_regions(regions)"""
    )

    # Update navigate_to
    content = content.replace(
        "            self.nav_bar.set_address(addr)",
        """            self.nav_bar.set_address(addr)
            if self.nav_band:
                self.nav_band.set_current(addr)"""
    )

    path.write_text(content, encoding="utf-8")
    print("  ✓ Navigation band linked")
else:
    print("  ✓ Already linked")
PYEOF
echo ""

# ============================================
# 4. ANIMATIONS — LINK
# ============================================
echo -e "${B}[4/9]${D} Linking animations..."

python3 << 'PYEOF'
from pathlib import Path

path = Path("src/gui_pro/main_window.py")
content = path.read_text(encoding="utf-8")

if "animate_click" not in content:
    # Add import
    content = content.replace(
        "from .panels.navigation_bar import NavigationBar",
        """from .panels.navigation_bar import NavigationBar

try:
    from .animations import animate_click
except ImportError:
    def animate_click(w):
        pass"""
    )

    # Use in run_cmd
    content = content.replace(
        "    def run_cmd(self, cmd_name):",
        """    def animate_click_feedback(self, widget=None):
        '''Visual feedback on click'''
        try:
            if widget:
                animate_click(widget)
        except Exception:
            pass

    def run_cmd(self, cmd_name):"""
    )

    path.write_text(content, encoding="utf-8")
    print("  ✓ Animations linked")
else:
    print("  ✓ Already linked")
PYEOF
echo ""

# ============================================
# 5. EXTENSION LOADER — LINK
# ============================================
echo -e "${B}[5/9]${D} Linking extension loader..."

python3 << 'PYEOF'
from pathlib import Path

path = Path("src/gui_pro/main_window.py")
content = path.read_text(encoding="utf-8")

if "extension_loader" not in content:
    # Load extensions on startup
    content = content.replace(
        "    def _initial_load(self):",
        """    def load_extensions(self):
        '''Load user extensions from app/extensions/'''
        try:
            from .extension_loader import ExtensionLoader
            loader = ExtensionLoader(self.dxg)
            loaded, failed = loader.load_all()

            total = sum(len(v) for v in loaded.values())
            if total > 0:
                self.log(f"✓ Loaded {total} extensions")
            for source, files in loaded.items():
                if files:
                    self.log(f"  {source}: {len(files)} files")
        except Exception as e:
            self.log(f"  [X] Extensions: {e}")

    def _initial_load(self):"""
    )

    # Call in initial load
    content = content.replace(
        """        self.log("▶ Shortcuts:")
        self.log("  Ctrl+1-9  Toggle panels")""",
        """        self.log("▶ Loading extensions...")
        self.load_extensions()
        self.log("")

        self.log("▶ Shortcuts:")
        self.log("  Ctrl+1-9  Toggle panels")"""
    )

    path.write_text(content, encoding="utf-8")
    print("  ✓ Extension loader linked")
else:
    print("  ✓ Already linked")
PYEOF
echo ""

# ============================================
# 6. WORKFLOW ENGINE — LINK
# ============================================
echo -e "${B}[6/9]${D} Linking workflow engine..."

python3 << 'PYEOF'
from pathlib import Path

path = Path("launch_gui_pro.py")
content = path.read_text(encoding="utf-8")

if "workflow_engine" not in content:
    # Update workflow handling
    content = content.replace(
        """        # Start workflow
        if workflow == "static":""",
        """        # Setup workflow engine
        try:
            from gui_pro.workflow_engine import WorkflowEngine
            engine = WorkflowEngine(dxg, window)

            # Connect log
            engine.log_message.connect(window.log)
        except Exception as e:
            print(f"[!] Workflow engine: {e}")
            engine = None

        # Start workflow
        if workflow == "static":"""
    )

    # Use engine
    content = content.replace(
        '''        if workflow == "static":
            exe = data.get("exe")
            pdb = data.get("pdb")
            if exe:
                QTimer.singleShot(500, lambda: window.log(f"📂 Static: {exe}"))
                if pdb:
                    QTimer.singleShot(700, lambda: _load_pdb(window, pdb))''',
        '''        if workflow == "static":
            exe = data.get("exe")
            pdb = data.get("pdb")
            if exe and engine:
                QTimer.singleShot(500, lambda: engine.start_static(exe, pdb))
            elif exe:
                QTimer.singleShot(500, lambda: window.log(f"📂 Static: {exe}"))
                if pdb:
                    QTimer.singleShot(700, lambda: _load_pdb(window, pdb))'''
    )

    content = content.replace(
        '''        elif workflow == "live":
            game = data.get("game")
            if game:
                QTimer.singleShot(500, lambda: window._launch(game))''',
        '''        elif workflow == "live":
            game = data.get("game")
            if game and engine:
                QTimer.singleShot(500, lambda: engine.start_live(game))
            elif game:
                QTimer.singleShot(500, lambda: window._launch(game))'''
    )

    path.write_text(content, encoding="utf-8")
    print("  ✓ Workflow engine linked")
else:
    print("  ✓ Already linked")
PYEOF
echo ""

# ============================================
# 7. BUILD EXE —--onedir (WORKING!)
# ============================================
echo -e "${B}[7/9]${D} Creating working build_exe.bat..."

cat > FIXES2/DXG/build_exe.bat << 'ENDOFFILE'
@echo off
chcp 65001 >nul
title DXG EXE Builder
color 0B
cls
cd /d "%~dp0"

echo ============================================
echo   DXG EXE Builder v26
echo ============================================
echo   Working dir: %cd%
echo.

:: ============================================
:: Checks
:: ============================================
python --version >nul 2>&1
if errorlevel 1 (
    echo [!] Python not found
    pause
    exit /b
)

python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo [!] PyInstaller not found
    echo     Run install.bat first
    pause
    exit /b
)

python -c "import PySide6" >nul 2>&1
if errorlevel 1 (
    echo [!] PySide6 not found
    echo     Run install_pyside.bat first
    pause
    exit /b
)

if not exist "launch_gui_pro.py" (
    echo [!] launch_gui_pro.py not found
    pause
    exit /b
)

echo [+] Prerequisites OK
echo.

:: ============================================
:: Clean
:: ============================================
echo [1/5] Cleaning...

if exist build rmdir /s /q build 2>nul
if exist dist rmdir /s /q dist 2>nul
if exist DXG.spec del /q DXG.spec 2>nul

:: ============================================
:: Build (--onedir = WORKING EXE)
:: ============================================
echo [2/5] Building DXG.exe (--onedir mode)...
echo.
echo       This creates a FOLDER with DXG.exe inside
echo       Takes 5-15 minutes
echo.

pyinstaller ^
    --onedir ^
    --name "DXG" ^
    --console ^
    --noconfirm ^
    --clean ^
    --add-data "src;src" ^
    --add-data "app;app" ^
    --hidden-import=customtkinter ^
    --hidden-import=tkinter ^
    --hidden-import=frida ^
    --hidden-import=capstone ^
    --hidden-import=keystone ^
    --hidden-import=rich ^
    --hidden-import=pefile ^
    --hidden-import=psutil ^
    --hidden-import=win32api ^
    --hidden-import=wmi ^
    --hidden-import=PIL ^
    --hidden-import=darkdetect ^
    --hidden-import=PySide6 ^
    --hidden-import=PySide6.QtCore ^
    --hidden-import=PySide6.QtGui ^
    --hidden-import=PySide6.QtWidgets ^
    --hidden-import=PySide6.QtSvg ^
    --collect-all customtkinter ^
    --collect-all PySide6 ^
    --collect-all frida ^
    --collect-all capstone ^
    --collect-all rich ^
    launch_gui_pro.py

if not exist "dist\DXG\DXG.exe" (
    echo.
    echo [!] BUILD FAILED
    pause
    exit /b
)

:: ============================================
:: Copy runtime files
:: ============================================
echo.
echo [3/5] Copying runtime files...

if exist app xcopy /E /I /Q /Y app "dist\DXG\app" >nul 2>&1
if exist src xcopy /E /I /Q /Y src "dist\DXG\src" >nul 2>&1
if exist wheels xcopy /E /I /Q /Y wheels "dist\DXG\wheels" >nul 2>&1

echo   [+] app\ copied
echo   [+] src\ copied
echo   [+] wheels\ copied

:: ============================================
:: Create launchers
:: ============================================
echo.
echo [4/5] Creating launchers...

(
echo Set WshShell = CreateObject^("WScript.Shell"^)
echo Set fso = CreateObject^("Scripting.FileSystemObject"^)
echo ScriptDir = fso.GetParentFolderName^(WScript.ScriptFullName^)
echo WshShell.CurrentDirectory = ScriptDir
echo WshShell.Run "DXG.exe", 0, False
) > "dist\DXG\Run_DXG.vbs"

(
echo @echo off
echo cd /d "%%~dp0"
echo DXG.exe
echo pause
) > "dist\DXG\Run_DXG.bat"

:: ============================================
:: Portable package
:: ============================================
echo.
echo [5/5] Creating portable package...

if exist DXG_Portable rmdir /s /q DXG_Portable 2>nul
xcopy /E /I /Q /Y dist\DXG DXG_Portable >nul 2>&1

echo.
echo ============================================
echo   BUILD SUCCESS
echo ============================================
echo.
echo   [+] EXE folder:   %cd%\dist\DXG\
echo   [+] EXE file:     %cd%\dist\DXG\DXG.exe
echo   [+] Portable:     %cd%\DXG_Portable\
echo.
echo   To run:
echo     DXG_Portable\Run_DXG.vbs
echo.
echo   Distribution:
echo     Copy entire DXG_Portable\ folder
echo.
pause
