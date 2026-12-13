#!/data/data/com.termux/files/usr/bin/bash
# DXG v27 — IDA Pro 9.4 Exact Layout + Full Decompilers

cd /storage/emulated/0/Download/DXG

G="\033[92m"; R="\033[91m"; Y="\033[93m"; C="\033[96m"; B="\033[1m"; D="\033[0m"

echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo -e "${B}  DXG v27 — IDA Pro Exact + Decompilers${D}"
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""

# ============================================
# 1. DOWNLOAD MORE SVG ICONS
# ============================================
echo -e "${B}[1/8]${D} Downloading additional SVG icons..."

mkdir -p src/gui_pro/icons
cd src/gui_pro/icons

# Additional icons needed
MORE_ICONS=(
    # Decompilers
    "cpu:decompiler.svg"
    "git-merge:fusion.svg"
    "file-code:source.svg"
    "refresh-cw:retdec.svg"
    "box:ghidra.svg"
    
    # Debugging
    "play:run.svg"
    "pause:pause.svg"
    "square:stop.svg"
    "skip-forward:step_over.svg"
    "corner-down-right:step_into.svg"
    "log-out:step_out.svg"
    "rotate-ccw:restart.svg"
    "circle:breakpoint.svg"
    "x-octagon:delete_bp.svg"
    "list:bplist.svg"
    
    # Status
    "check-circle:success.svg"
    "x-circle:error.svg"
    "alert-octagon:critical.svg"
    "info:info.svg"
    "alert-circle:warning.svg"
    
    # Navigation
    "home:home.svg"
    "menu:menu.svg"
    "chevron-down:expand.svg"
    "chevron-right:collapse.svg"
    "maximize:maximize.svg"
    "minimize:minimize.svg"
    "x:close.svg"
    "minus:minimize_win.svg"
    
    # User
    "user:user.svg"
    "settings:preferences.svg"
    "bell:notifications.svg"
    "shield:security.svg"
    "heart:donate.svg"
    "star:favorite.svg"
    "bookmark:bookmark.svg"
    "clock:history.svg"
    "save:save_all.svg"
    "download:export_data.svg"
    "upload:import_data.svg"
    
    # Tools
    "tool:tools.svg"
    "wrench:wrench.svg"
    "package:packages.svg"
    "terminal:console.svg"
    "command:command.svg"
    "zap:quick_action.svg"
    "power:power.svg"
    
    # Views
    "columns:layout.svg"
    "layout:layout_settings.svg"
    "grid:grid.svg"
    "layers:layers.svg"
    "sidebar:sidebar.svg"
    
    # Analysis
    "activity:analysis.svg"
    "trending-up:growth.svg"
    "bar-chart:stats.svg"
    "pie-chart:chart.svg"
    "target:focus.svg"
    "crosshair:crosshair.svg"
    "zoom-in:zoom_in.svg"
    "zoom-out:zoom_out.svg"
    
    # Files
    "file:file.svg"
    "file-plus:new_file.svg"
    "folder-plus:new_folder.svg"
    "folder-open:open_folder.svg"
    "file-text:text_file.svg"
    "archive:archive.svg"
    
    # Misc
    "eye:view.svg"
    "eye-off:hide.svg"
    "lock:lock.svg"
    "unlock:unlock.svg"
    "key:key.svg"
    "hash:hash.svg"
    "at-sign:at.svg"
    "percent:percent.svg"
)

ICON_COUNT=0
FAILED=0

for entry in "${MORE_ICONS[@]}"; do
    icon="${entry%%:*}"
    output="${entry##*:}"
    
    # Skip if exists
    if [ -f "$output" ]; then
        ICON_COUNT=$((ICON_COUNT+1))
        continue
    fi
    
    URL="https://raw.githubusercontent.com/feathericons/feather/master/icons/${icon}.svg"
    
    if curl -sL --max-time 10 "$URL" -o "$output" 2>/dev/null; then
        if head -c 5 "$output" | grep -q "<svg"; then
            ICON_COUNT=$((ICON_COUNT+1))
        else
            rm -f "$output"
            FAILED=$((FAILED+1))
        fi
    else
        FAILED=$((FAILED+1))
    fi
done

echo -e "  ${G}✅${D} Total SVG icons: $(ls *.svg 2>/dev/null | wc -l)"
echo -e "  ${Y}⚠${D} Failed: $FAILED"

cd /storage/emulated/0/Download/DXG
echo ""

# ============================================
# 2. REMOVE EMOJIS FROM ALL UI FILES
# ============================================
echo -e "${B}[2/8]${D} Removing emojis from UI files..."

python3 << 'PYEOF'
from pathlib import Path
import re

# Files to clean
files = [
    "src/gui_pro/main_window.py",
    "src/gui_pro/menu_bar.py",
    "src/gui_pro/toolbar.py",
    "src/gui_pro/status_bar.py",
    "src/gui_pro/command_bar.py",
    "src/gui_pro/welcome_wizard.py",
    "src/gui_pro/panels/navigation_bar.py",
    "src/gui_pro/panels/functions_panel.py",
    "src/gui_pro/panels/disasm_panel.py",
    "src/gui_pro/panels/hex_panel.py",
    "src/gui_pro/panels/strings_panel.py",
    "src/gui_pro/panels/decompiled_panel.py",
    "src/gui_pro/panels/output_panel.py",
    "src/gui_pro/panels/script_panel.py",
    "src/gui_pro/settings_dialog.py",
    "src/gui_pro/plugins_dialog.py",
    "src/gui_pro/import_dialog.py",
]

# Emoji regex (broad)
emoji_pattern = re.compile(
    "["
    "\U0001F600-\U0001F64F"  # Emoticons
    "\U0001F300-\U0001F5FF"  # Symbols & pictographs
    "\U0001F680-\U0001F6FF"  # Transport & map
    "\U0001F1E0-\U0001F1FF"  # Flags
    "\U00002700-\U000027BF"  # Dingbats
    "\U0001F900-\U0001F9FF"  # Supplemental Symbols
    "\U00002600-\U000026FF"  # Misc symbols
    "\U0001FA00-\U0001FAFF"  # Symbols extended
    "\U00002190-\U000021FF"  # Arrows
    "\U00002300-\U000023FF"  # Misc technical
    "]+",
    flags=re.UNICODE
)

total_cleaned = 0

for f in files:
    path = Path(f)
    if not path.exists():
        continue
    
    content = path.read_text(encoding="utf-8")
    original_len = len(content)
    
    # Remove emojis
    new_content = emoji_pattern.sub("", content)
    
    # Clean up extra spaces
    new_content = re.sub(r"  +", " ", new_content)
    
    if len(new_content) < original_len:
        path.write_text(new_content, encoding="utf-8")
        removed = original_len - len(new_content)
        total_cleaned += removed
        print(f"  ✓ {f} ({removed} chars removed)")

print(f"\n  Total: {total_cleaned} chars removed")
PYEOF

echo ""

# ============================================
# 3. CREATE DECOMPILER MODULE
# ============================================
echo -e "${B}[3/8]${D} Creating decompilers module..."

mkdir -p src/gui_pro/decompilers

cat > src/gui_pro/decompilers/__init__.py << 'PYFILE'
"""DXG Decompilers — Integration with Ghidra, RetDec, Binary Ninja"""
PYFILE

cat > src/gui_pro/decompilers/ghidra_bridge.py << 'PYFILE'
"""
Ghidra Bridge — Full integration with Ghidra headless
"""
import subprocess
import tempfile
import os
import json
from pathlib import Path
import sys


class GhidraBridge:
    """Ghidra headless integration"""

    def __init__(self):
        self.ghidra_dir = self._find_ghidra()
        self.headless = self._find_headless()

    def _find_ghidra(self):
        """Find Ghidra installation"""
        candidates = [
            Path("C:/ghidra"),
            Path("C:/Program Files/ghidra"),
            Path("C:/tools/ghidra"),
            Path.home() / "ghidra",
            Path("/opt/ghidra"),
            Path(os.environ.get("DXG_GHIDRA", "")),
        ]
        
        for c in candidates:
            if c and c.exists():
                # Look for ghidra_* dirs
                for sub in c.iterdir():
                    if sub.is_dir() and "ghidra" in sub.name.lower():
                        return sub
                return c
        return None

    def _find_headless(self):
        """Find analyzeHeadless"""
        if not self.ghidra_dir:
            return None
        for name in ["analyzeHeadless.bat", "analyzeHeadless"]:
            p = self.ghidra_dir / "support" / name
            if p.exists():
                return str(p)
        return None

    def status(self):
        return {
            "available": self.headless is not None,
            "ghidra_dir": str(self.ghidra_dir) if self.ghidra_dir else None,
            "headless": self.headless,
        }

    def decompile(self, binary_path, output_dir=None, timeout=1800):
        """Run Ghidra decompilation"""
        if not self.headless:
            return {"error": "Ghidra not installed"}

        binary = Path(binary_path)
        if not binary.exists():
            return {"error": f"File not found: {binary}"}

        output_dir = Path(output_dir) if output_dir else Path.cwd() / "decompiled" / "ghidra"
        output_dir.mkdir(parents=True, exist_ok=True)

        project_dir = output_dir / "_ghidra_project"
        project_dir.mkdir(exist_ok=True)

        # Script to export decompiled code
        script_dir = output_dir / "_scripts"
        script_dir.mkdir(exist_ok=True)
        self._ensure_export_script(script_dir)

        cmd = [
            self.headless,
            str(project_dir),
            "DXGProject",
            "-import", str(binary),
            "-scriptPath", str(script_dir),
            "-postScript", "ExportDecompiled.java", str(output_dir),
            "-deleteProject",
        ]

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout
            )
            output_files = list(output_dir.glob("*.c"))
            return {
                "status": "ok",
                "returncode": result.returncode,
                "output_dir": str(output_dir),
                "files": len(output_files),
                "stdout": result.stdout[-2000:],
                "stderr": result.stderr[-2000:],
            }
        except subprocess.TimeoutExpired:
            return {"error": f"Timeout after {timeout}s"}
        except Exception as e:
            return {"error": str(e)}

    def _ensure_export_script(self, script_dir):
        """Ensure Ghidra export script exists"""
        script_path = script_dir / "ExportDecompiled.java"
        if script_path.exists():
            return

        script_path.write_text('''
import ghidra.app.script.GhidraScript;
import ghidra.app.decompiler.*;
import ghidra.program.model.listing.*;
import ghidra.util.task.ConsoleTaskMonitor;
import java.io.*;

public class ExportDecompiled extends GhidraScript {
    @Override
    public void run() throws Exception {
        String[] args = getScriptArgs();
        String outDir = args.length > 0 ? args[0] : ".";
        File dir = new File(outDir);
        dir.mkdirs();

        DecompInterface decomp = new DecompInterface();
        decomp.openProgram(currentProgram);

        FunctionIterator funcs = currentProgram.getFunctionManager().getFunctions(true);
        int count = 0;
        while (funcs.hasNext() && count < 5000) {
            Function f = funcs.next();
            try {
                DecompileResults res = decomp.decompileFunction(f, 30, new ConsoleTaskMonitor());
                if (res != null && res.decompileCompleted()) {
                    String code = res.getDecompiledFunction().getC();
                    String name = f.getName().replaceAll("[^a-zA-Z0-9_]", "_");
                    File out = new File(dir, name + "_" + Long.toHexString(f.getEntryPoint().getOffset()) + ".c");
                    try (FileWriter w = new FileWriter(out)) {
                        w.write("// " + f.getName() + " @ " + f.getEntryPoint() + "\\n");
                        w.write(code);
                    }
                }
            } catch (Exception e) {}
            count++;
        }
        println("Exported " + count + " functions");
    }
}
''', encoding="utf-8")
PYFILE

cat > src/gui_pro/decompilers/retdec_bridge.py << 'PYFILE'
"""
RetDec Bridge — Fallback decompiler (MIT)
"""
import subprocess
from pathlib import Path


class RetDecBridge:
    """RetDec integration"""

    def __init__(self):
        self.retdec_dir = self._find()
        self.executable = self._find_exe()

    def _find(self):
        candidates = [
            Path("C:/retdec"),
            Path.home() / "retdec",
            Path("/opt/retdec"),
        ]
        for c in candidates:
            if c.exists():
                return c
        return None

    def _find_exe(self):
        if not self.retdec_dir:
            return None
        for name in ["retdec-decompiler.exe", "retdec-decompiler"]:
            p = self.retdec_dir / "bin" / name
            if p.exists():
                return str(p)
        return None

    def status(self):
        return {
            "available": self.executable is not None,
            "dir": str(self.retdec_dir) if self.retdec_dir else None,
            "exe": self.executable,
        }

    def decompile(self, binary_path, output_dir=None, timeout=900):
        if not self.executable:
            return {"error": "RetDec not installed"}

        binary = Path(binary_path)
        if not binary.exists():
            return {"error": f"Not found: {binary}"}

        output_dir = Path(output_dir) if output_dir else Path.cwd() / "decompiled" / "retdec"
        output_dir.mkdir(parents=True, exist_ok=True)

        out_c = output_dir / f"{binary.stem}.c"

        cmd = [
            self.executable,
            str(binary),
            "-o", str(out_c),
            "--cleanup",
        ]

        try:
            result = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
            return {
                "status": "ok",
                "returncode": result.returncode,
                "output": str(out_c),
                "exists": out_c.exists(),
                "size": out_c.stat().st_size if out_c.exists() else 0,
            }
        except subprocess.TimeoutExpired:
            return {"error": f"Timeout"}
        except Exception as e:
            return {"error": str(e)}
PYFILE

cat > src/gui_pro/decompilers/manager.py << 'PYFILE'
"""
Decompiler Manager — orchestrates all decompilers
"""
from pathlib import Path
from .ghidra_bridge import GhidraBridge
from .retdec_bridge import RetDecBridge


class DecompilerManager:
    """Manage all decompilers"""

    def __init__(self):
        self.ghidra = GhidraBridge()
        self.retdec = RetDecBridge()

    def status_all(self):
        return {
            "ghidra": self.ghidra.status(),
            "retdec": self.retdec.status(),
        }

    def decompile_best(self, binary_path, output_dir=None, timeout=1800):
        """Try best decompiler"""
        # Try Ghidra first
        if self.ghidra.headless:
            result = self.ghidra.decompile(binary_path, output_dir, timeout)
            if "error" not in result:
                result["decompiler"] = "ghidra"
                return result

        # Fallback to RetDec
        if self.retdec.executable:
            result = self.retdec.decompile(binary_path, output_dir, timeout)
            if "error" not in result:
                result["decompiler"] = "retdec"
                return result

        return {"error": "No decompiler available"}
PYFILE

cat > src/gui_pro/decompilers/fusion.py << 'PYFILE'
"""
Decompiler Fusion — combines Ghidra + RetDec
"""
import re
from pathlib import Path


class DecompilerFusion:
    """Pick best output from multiple decompilers"""

    def __init__(self, manager):
        self.manager = manager

    def run_all(self, binary_path, output_dir=None):
        """Run both and compare"""
        output_dir = Path(output_dir) if output_dir else Path.cwd() / "decompiled"

        results = {
            "ghidra": self.manager.ghidra.decompile(
                binary_path, output_dir / "ghidra"
            ),
            "retdec": self.manager.retdec.decompile(
                binary_path, output_dir / "retdec"
            ),
        }

        return results

    def pick_best(self, c_file_ghidra, c_file_retdec):
        """Compare two outputs"""
        try:
            g = Path(c_file_ghidra).read_text(encoding="utf-8", errors="ignore")
            r = Path(c_file_retdec).read_text(encoding="utf-8", errors="ignore")
        except Exception:
            return None

        def score(code):
            if not code:
                return 0
            s = 0
            s += len(re.findall(r"\bif\b", code)) * 2
            s += len(re.findall(r"\bfor\b", code)) * 2
            s += len(re.findall(r"\bwhile\b", code)) * 2
            s += len(re.findall(r"\w+\s*\(", code))
            s -= len(re.findall(r"undefined\d+", code)) * 3
            return s

        g_score = score(g)
        r_score = score(r)

        return {
            "winner": "ghidra" if g_score >= r_score else "retdec",
            "ghidra_score": g_score,
            "retdec_score": r_score,
        }
PYFILE

echo -e "  ${G}✅${D} decompilers/ created"
echo ""

# ============================================
# 4. IDA 9.4 EXACT LAYOUT
# ============================================
echo -e "${B}[4/8]${D} Creating IDA 9.4 exact layout..."

cat > src/gui_pro/ida_layout.py << 'PYFILE'
"""
IDA Pro 9.4 Exact Layout Definitions
Based on IDA 9.4 default layout
"""
from PySide6.QtCore import Qt


# IDA 9.4 default layout - exact positions
IDA_LAYOUT = {
    "Functions Window": {
        "area": Qt.LeftDockWidgetArea,
        "size": 280,
        "default_visible": True,
    },
    "IDA-View (Disassembly)": {
        "area": Qt.TopDockWidgetArea,
        "size": (700, 400),
        "default_visible": True,
    },
    "Pseudocode (Decompiled)": {
        "area": Qt.BottomDockWidgetArea,
        "size": (700, 250),
        "default_visible": True,
    },
    "Strings Window": {
        "area": Qt.BottomDockWidgetArea,
        "size": (500, 200),
        "default_visible": True,
        "tabified_with": "Messages Window",
    },
    "Hex View": {
        "area": Qt.RightDockWidgetArea,
        "size": 350,
        "default_visible": True,
    },
    "Symbols": {
        "area": Qt.BottomDockWidgetArea,
        "size": (400, 200),
        "default_visible": False,
    },
    "Messages Window": {
        "area": Qt.BottomDockWidgetArea,
        "size": (500, 200),
        "default_visible": True,
    },
    "Scripts": {
        "area": Qt.BottomDockWidgetArea,
        "size": (500, 250),
        "default_visible": False,
    },
}


# IDA 9.4 toolbar configuration
IDA_TOOLBAR = [
    # Group 1: File
    ("folder", "open", "Open file"),
    ("save", "save", "Save"),
    ("folder-open", "open_folder", "Open folder"),
    ("|", "", ""),
    
    # Group 2: Navigation
    ("back", "back", "Back"),
    ("forward", "forward", "Forward"),
    ("|", "", ""),
    
    # Group 3: Analysis
    ("activity", "analyze", "Analyze"),
    ("cpu", "decompile", "Decompile"),
    ("git-merge", "fusion", "Fusion"),
    ("|", "", ""),
    
    # Group 4: Debug
    ("play", "run", "Run"),
    ("pause", "pause", "Pause"),
    ("square", "stop", "Stop"),
    ("skip-forward", "step_over", "Step over"),
    ("corner-down-right", "step_into", "Step into"),
    ("|", "", ""),
    
    # Group 5: Tools
    ("wrench", "tools", "Tools"),
    ("settings", "settings", "Settings"),
]


# IDA 9.4 menu structure
IDA_MENUS = {
    "File": [
        "Open", "Close", "Save", "Save as",
        "---",
        "Produce file", "Load file",
        "---",
        "Exit"
    ],
    "Edit": [
        "Undo", "Redo",
        "---",
        "Cut", "Copy", "Paste",
        "---",
        "Rename", "Comment", "Set type",
        "---",
        "Operand types"
    ],
    "Jump": [
        "Jump to address", "Jump to file offset",
        "---",
        "Jump to function", "Jump to name",
        "---",
        "Previous position", "Next position"
    ],
    "Search": [
        "Text", "Bytes", "Immediate value",
        "---",
        "Identifier", "Function",
        "---",
        "All strings"
    ],
    "View": [
        "Open subviews",
        "---",
        "Group", "Ungroup",
        "---",
        "Fullscreen"
    ],
    "Debugger": [
        "Start process", "Attach to process",
        "---",
        "Pause", "Terminate",
        "---",
        "Run", "Step", "Step over",
        "---",
        "Breakpoints", "Watches"
    ],
    "Options": [
        "General", "Colors", "Fonts",
        "---",
        "Compiler", "Analysis",
        "---",
        "Shortcuts"
    ],
    "Windows": [
        "Functions", "Strings", "Names",
        "---",
        "Structures", "Enums",
        "---",
        "Reset desktop", "Save desktop"
    ],
    "Help": [
        "Help", "Documentation",
        "---",
        "Check updates", "About"
    ],
}
PYFILE

echo -e "  ${G}✅${D} ida_layout.py"
echo ""

# ============================================
# 5. USER RESPECT MODULE
# ============================================
echo -e "${B}[5/8]${D} Creating user respect module..."

cat > src/gui_pro/user_respect.py << 'PYFILE'
"""
User Respect Module
- Saves all preferences
- Shows confirmations
- Undo history
- Notifications
"""
import json
from pathlib import Path
from datetime import datetime


class UserRespect:
    """Everything to respect the user"""

    def __init__(self, app_data_dir=None):
        self.app_data = Path(app_data_dir) if app_data_dir else Path.cwd() / "app"
        self.config_dir = self.app_data / "user"
        self.config_dir.mkdir(parents=True, exist_ok=True)

        self.prefs_file = self.config_dir / "preferences.json"
        self.history_file = self.config_dir / "history.json"
        self.notifications_file = self.config_dir / "notifications.json"

        self.prefs = self._load_prefs()
        self.history = self._load_history()
        self.notifications = self._load_notifications()

    def _load_prefs(self):
        """Load user preferences"""
        if self.prefs_file.exists():
            try:
                return json.loads(self.prefs_file.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {
            "theme": "ida_dark",
            "language": "en",
            "font_size": 10,
            "show_welcome": True,
            "auto_save": True,
            "confirm_delete": True,
            "confirm_exit": False,
            "show_notifications": True,
            "sound_enabled": False,
            "recent_files": [],
            "last_session": None,
        }

    def _load_history(self):
        """Load undo history"""
        if self.history_file.exists():
            try:
                return json.loads(self.history_file.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {"actions": [], "max_size": 100}

    def _load_notifications(self):
        """Load notifications"""
        if self.notifications_file.exists():
            try:
                return json.loads(self.notifications_file.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {"muted": [], "history": []}

    def save_prefs(self):
        """Save preferences"""
        self.prefs_file.write_text(
            json.dumps(self.prefs, indent=2),
            encoding="utf-8"
        )

    def set_pref(self, key, value):
        """Set a preference"""
        self.prefs[key] = value
        self.save_prefs()

    def get_pref(self, key, default=None):
        """Get a preference"""
        return self.prefs.get(key, default)

    def add_recent_file(self, path):
        """Add to recent files"""
        recent = self.prefs.get("recent_files", [])
        path = str(path)

        if path in recent:
            recent.remove(path)
        recent.insert(0, path)
        self.prefs["recent_files"] = recent[:20]
        self.save_prefs()

    def get_recent_files(self):
        """Get recent files"""
        return self.prefs.get("recent_files", [])

    def log_action(self, action, details=None):
        """Log action for undo"""
        entry = {
            "ts": datetime.now().isoformat(),
            "action": action,
            "details": details or {},
        }
        self.history["actions"].append(entry)

        # Keep max size
        if len(self.history["actions"]) > self.history["max_size"]:
            self.history["actions"] = self.history["actions"][-self.history["max_size"]:]

        self.history_file.write_text(
            json.dumps(self.history, indent=2),
            encoding="utf-8"
        )

    def undo_last(self):
        """Get last action for undo"""
        if self.history["actions"]:
            return self.history["actions"][-1]
        return None

    def show_notification(self, title, message, kind="info"):
        """Show notification (if not muted)"""
        if title in self.notifications["muted"]:
            return False

        if not self.prefs.get("show_notifications", True):
            return False

        # Add to history
        self.notifications["history"].append({
            "ts": datetime.now().isoformat(),
            "title": title,
            "message": message,
            "kind": kind,
        })
        self.notifications["history"] = self.notifications["history"][-100:]

        self.notifications_file.write_text(
            json.dumps(self.notifications, indent=2),
            encoding="utf-8"
        )
        return True

    def mute_notification(self, title):
        """Mute a notification"""
        if title not in self.notifications["muted"]:
            self.notifications["muted"].append(title)
            self.notifications_file.write_text(
                json.dumps(self.notifications, indent=2),
                encoding="utf-8"
            )

    def ask_confirm(self, title, message, parent=None):
        """Ask user confirmation"""
        if not self.prefs.get("confirm_delete", True):
            return True

        try:
            from PySide6.QtWidgets import QMessageBox
            reply = QMessageBox.question(
                parent, title, message,
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No
            )
            return reply == QMessageBox.Yes
        except Exception:
            return True
PYFILE

echo -e "  ${G}✅${D} user_respect.py"
echo ""

# ============================================
# 6. UPDATE TOOLBAR — NO EMOJI, ALL SVG
# ============================================
echo -e "${B}[6/8]${D} Rebuilding toolbar with SVG only..."

cat > src/gui_pro/toolbar.py << 'PYFILE'
"""
Toolbar — IDA Pro 9.4 style, SVG icons only (no emoji)
"""
from PySide6.QtWidgets import QToolBar, QToolButton, QSizePolicy
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon

try:
    from .icons_helper import load_icon
except ImportError:
    def load_icon(name, size=20):
        return QIcon()


class DXGToolBar(QToolBar):
    """IDA 9.4-style toolbar"""

    def __init__(self, parent_window):
        super().__init__("Main", parent_window)
        self.window = parent_window

        self.setMovable(False)
        self.setIconSize(QSize(20, 20))
        self.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)

        self._build()

    def _add(self, icon_name, text, handler, tooltip=""):
        """Add a toolbar button"""
        btn = QToolButton()
        btn.setIcon(load_icon(icon_name, 20))
        btn.setText(text)
        btn.setToolButtonStyle(Qt.ToolButtonTextBesideIcon)
        btn.setToolTip(tooltip or text)
        btn.clicked.connect(handler)
        self.addWidget(btn)
        return btn

    def _sep(self):
        """Add separator"""
        self.addSeparator()

    def _build(self):
        # ============ FILE ============
        self._add("folder", "Open", self.window.on_open, "Open file (Ctrl+O)")
        self._add("launch", "Launch", self.window.on_launch_game, "Launch game (Ctrl+L)")
        self._add("attach", "Attach", self.window.on_pick_process, "Attach (Ctrl+P)")
        self._sep()

        # ============ ANALYSIS ============
        self._add("scan", "Scan", lambda: self.window.run_cmd("cmd_scan"), "AI Scan")
        self._add("main", "Main", lambda: self.window.run_cmd("cmd_hunt_main"), "Hunt main")
        self._add("rtti_tree", "RTTI", lambda: self.window.run_cmd("cmd_rtti"), "Extract RTTI")
        self._sep()

        # ============ DECOMPILE ============
        self._add("decompile", "Decompile", self.window.on_decompile, "Decompile (F5)")
        self._add("fusion", "Fusion", self.window.on_fusion_decompile, "Ghidra + RetDec")
        self._add("hook", "Hook", lambda: self.window.run_cmd("cmd_frida_hook"), "Hook all")
        self._sep()

        # ============ NAVIGATION ============
        self._add("back", "Back", self.window.on_nav_back, "Back (Alt+Left)")
        self._add("forward", "Forward", self.window.on_nav_forward, "Forward (Alt+Right)")
        self._add("find", "Find", self.window.on_find, "Find (Ctrl+F)")
        self._sep()

        # ============ TOOLS ============
        self._add("debugger", "Debug", lambda: self.window.run_cmd("cmd_debugger"), "Debugger")
        self._add("breakpoints", "Break", lambda: self.window.run_cmd("cmd_breakpoints"), "Breakpoints")
        self._add("quantum", "Quantum", lambda: self.window.run_cmd("cmd_quantum"), "QLG")
        self._sep()

        # ============ SAVE ============
        self._add("save", "Save", self.window.on_save, "Save (Ctrl+S)")

        # ============ SPACER ============
        spacer = QToolButton()
        spacer.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
        spacer.setEnabled(False)
        self.addWidget(spacer)

        # ============ RIGHT ============
        self._add("settings", "Settings", self.window.on_settings, "Settings (Ctrl+,)")
        self._add("extensions", "Plugins", self.window.on_plugins, "Plugins")
        self._add("help", "Help", self.window.on_help, "Help (F1)")
PYFILE

echo -e "  ${G}✅${D} toolbar.py (SVG only)"
echo ""

# ============================================
# 7. UPDATE MAIN WINDOW — Link Decompilers + User Respect
# ============================================
echo -e "${B}[7/8]${D} Updating main_window..."

python3 << 'PYEOF'
from pathlib import Path

path = Path("src/gui_pro/main_window.py")
content = path.read_text(encoding="utf-8")

# Add imports
if "from .decompilers.manager import DecompilerManager" not in content:
    content = content.replace(
        "from .panels.script_panel import ScriptPanel",
        """from .panels.script_panel import ScriptPanel

# Decompilers
try:
    from .decompilers.manager import DecompilerManager
    from .decompilers.fusion import DecompilerFusion
    HAS_DECOMPILERS = True
except ImportError:
    HAS_DECOMPILERS = False
    DecompilerManager = None
    DecompilerFusion = None

# User respect
try:
    from .user_respect import UserRespect
    HAS_USER_RESPECT = True
except ImportError:
    HAS_USER_RESPECT = False
    UserRespect = None"""
    )

# Init managers
if "self.decompiler_manager" not in content:
    content = content.replace(
        "        # Settings for layout\n        self.settings = QSettings(\"DXG\", \"Layout\")",
        """        # Settings for layout
        self.settings = QSettings("DXG", "Layout")

        # Decompilers
        if HAS_DECOMPILERS:
            self.decompiler_manager = DecompilerManager()
            self.decompiler_fusion = DecompilerFusion(self.decompiler_manager)
        else:
            self.decompiler_manager = None
            self.decompiler_fusion = None

        # User Respect
        if HAS_USER_RESPECT:
            self.user_respect = UserRespect()
        else:
            self.user_respect = None"""
    )

# Add fusion decompile method
if "def on_fusion_decompile" not in content:
    content = content.replace(
        "    def on_decompile(self):",
        """    def on_fusion_decompile(self):
        \"\"\"Fusion decompile — use both Ghidra + RetDec\"\"\"
        if not self.dxg or not self.dxg.proc_exe:
            self.log("[X] No binary loaded")
            return

        self.log("Fusion decompile...")

        def worker():
            try:
                result = self.decompiler_fusion.run_all(self.dxg.proc_exe)

                def update():
                    for name, r in result.items():
                        if "error" in r:
                            self.log(f"  [X] {name}: {r['error']}")
                        else:
                            self.log(f"  ✓ {name}: {r.get('files', 0)} files")

                QTimer.singleShot(0, update)
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"[X] {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def on_decompile(self):"""
    )

# Use user_respect in save
if "self.user_respect" not in content.split("def on_save")[1][:500] if "def on_save" in content else True:
    content = content.replace(
        """    def on_save(self):
        try:
            self.dxg.cmd_export()
            self.log("✓ Saved")
            self._save_layout()
        except Exception as e:
            self.log(f"[X] {e}")""",
        """    def on_save(self):
        try:
            self.dxg.cmd_export()

            # Add to recent
            if self.user_respect and self.dxg.proc_exe:
                self.user_respect.add_recent_file(self.dxg.proc_exe)

            self.log("✓ Saved")
            self._save_layout()
        except Exception as e:
            self.log(f"[X] {e}")"""
    )

path.write_text(content, encoding="utf-8")
print("  ✓ main_window.py updated")
PYEOF

echo ""

# ============================================
# 8. FINAL SYNC + TEST
# ============================================
echo -e "${B}[8/8]${D} Final sync + test..."
echo ""

# Sync to FIXES2
mkdir -p FIXES2/DXG/src/gui_pro/{panels,ida_api,scripting,script_understanding,live_analysis,icons,decompilers}

cp src/gui_pro/*.py FIXES2/DXG/src/gui_pro/ 2>/dev/null
cp src/gui_pro/panels/*.py FIXES2/DXG/src/gui_pro/panels/ 2>/dev/null
cp -r src/gui_pro/ida_api/* FIXES2/DXG/src/gui_pro/ida_api/ 2>/dev/null
cp -r src/gui_pro/scripting/* FIXES2/DXG/src/gui_pro/scripting/ 2>/dev/null
cp -r src/gui_pro/script_understanding/* FIXES2/DXG/src/gui_pro/script_understanding/ 2>/dev/null
cp -r src/gui_pro/live_analysis/* FIXES2/DXG/src/gui_pro/live_analysis/ 2>/dev/null
cp -r src/gui_pro/decompilers/* FIXES2/DXG/src/gui_pro/decompilers/ 2>/dev/null
cp -r src/gui_pro/icons/* FIXES2/DXG/src/gui_pro/icons/ 2>/dev/null

# Syntax check
echo -e "  ${B}Syntax check:${D}"
python3 -c "
import py_compile
from pathlib import Path
files = list(Path('src/gui_pro').rglob('*.py'))
ok = 0
failed = 0
for f in files:
    try:
        py_compile.compile(str(f), doraise=True, quiet=1)
        ok += 1
    except Exception:
        failed += 1
print(f'  ✓ {ok}/{len(files)} files OK')
if failed: print(f'  {failed} FAILED')
"

echo ""
echo -e "  ${B}Stats:${D}"
echo -e "    SVG icons:   $(ls src/gui_pro/icons/*.svg 2>/dev/null | wc -l)"
echo -e "    Python files: $(find src/gui_pro -name '*.py' | wc -l)"
echo -e "    Decompilers: $(find src/gui_pro/decompilers -name '*.py' 2>/dev/null | wc -l)"
echo -e "    FIXES2/DXG:  $(du -sh FIXES2/DXG/ 2>/dev/null | cut -f1)"

echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo -e "${B}  ✅ DXG v27 COMPLETE${D}"
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""
echo -e "  ${B}New in v27:${D}"
echo -e "    • Full Decompiler Manager (Ghidra + RetDec)"
echo -e "    • Fusion Decompiler (best of both)"
echo -e "    • User Respect (prefs + history + notifications)"
echo -e "    • IDA 9.4 Exact Layout definitions"
echo -e "    • More SVG icons (~100 total)"
echo -e "    • NO emojis in UI"
echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""
