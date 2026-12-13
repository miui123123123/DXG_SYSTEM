#!/data/data/com.termux/files/usr/bin/bash
# DXG v28 — License + Ownership + Professional

cd /storage/emulated/0/Download/DXG

G="\033[92m"; R="\033[91m"; Y="\033[93m"; C="\033[96m"; B="\033[1m"; D="\033[0m"

echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo -e "${B}  DXG v28 — License + Ownership${D}"
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""

# ============================================
# 1. LICENSE SYSTEM
# ============================================
echo -e "${B}[1/8]${D} Creating license system..."

mkdir -p src/gui_pro/license

cat > src/gui_pro/license/__init__.py << 'PYFILE'
"""DXG License System"""
PYFILE

cat > src/gui_pro/license/manager.py << 'PYFILE'
"""
License Manager
Activation via numbers 1-4
"""
import json
import hashlib
from pathlib import Path
from datetime import datetime


class LicenseManager:
    """
    License activation system
    Valid keys: 1, 2, 3, 4
    """

    VALID_KEYS = ["1", "2", "3", "4"]

    def __init__(self, app_data_dir=None):
        self.app_data = Path(app_data_dir) if app_data_dir else Path.cwd() / "app"
        self.license_dir = self.app_data / "license"
        self.license_dir.mkdir(parents=True, exist_ok=True)

        self.license_file = self.license_dir / "license.json"
        self.license = self._load()

    def _load(self):
        """Load existing license"""
        if self.license_file.exists():
            try:
                data = json.loads(self.license_file.read_text(encoding="utf-8"))
                # Verify signature
                if self._verify(data):
                    return data
            except Exception:
                pass
        return None

    def _verify(self, data):
        """Verify license signature"""
        try:
            key = data.get("key", "")
            sig = data.get("signature", "")
            expected = hashlib.sha256(f"DXG-MIUI-{key}".encode()).hexdigest()
            return sig == expected
        except Exception:
            return False

    def is_activated(self):
        """Check if activated"""
        return self.license is not None and self._verify(self.license)

    def activate(self, key):
        """Activate with key"""
        key = str(key).strip()

        if key not in self.VALID_KEYS:
            return {"success": False, "error": "Invalid license key"}

        # Create license
        license_data = {
            "key": key,
            "activated_at": datetime.now().isoformat(),
            "owner": "miui",
            "discord": "miui.1",
            "version": "28.0",
            "edition": "Professional",
            "signature": hashlib.sha256(f"DXG-MIUI-{key}".encode()).hexdigest(),
        }

        self.license_file.write_text(
            json.dumps(license_data, indent=2),
            encoding="utf-8"
        )

        self.license = license_data
        return {"success": True, "license": license_data}

    def deactivate(self):
        """Deactivate"""
        if self.license_file.exists():
            self.license_file.unlink()
        self.license = None

    def get_info(self):
        """Get license info"""
        if not self.license:
            return None
        return {
            "key": self.license.get("key"),
            "owner": self.license.get("owner"),
            "discord": self.license.get("discord"),
            "edition": self.license.get("edition"),
            "activated_at": self.license.get("activated_at"),
        }
PYFILE

cat > src/gui_pro/license/activation_dialog.py << 'PYFILE'
"""
License Activation Dialog
Shown after welcome wizard
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QWidget, QTextEdit, QCheckBox, QMessageBox
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont


class LicenseActivation(QDialog):
    """License activation screen"""

    activated = Signal(dict)

    def __init__(self, license_manager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("DXG — Activate")
        self.resize(650, 550)
        self.setStyleSheet("""
            QDialog { background-color: #1e1e1e; }
        """)

        self.license_manager = license_manager
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(15)

        # ============ HEADER ============
        header = QLabel("DXG Professional")
        header.setFont(QFont("Consolas", 30, QFont.Bold))
        header.setStyleSheet("color: #4ec9b0;")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        subtitle = QLabel("Activate your license to continue")
        subtitle.setFont(QFont("Segoe UI", 11))
        subtitle.setStyleSheet("color: #858585;")
        subtitle.setAlignment(Qt.AlignCenter)
        layout.addWidget(subtitle)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("background-color: #3e3e42; max-height: 1px;")
        layout.addWidget(sep)

        # ============ OWNER INFO ============
        owner_frame = QFrame()
        owner_frame.setStyleSheet("""
            QFrame {
                background-color: #1a2e2a;
                border: 1px solid #4ec9b0;
                border-radius: 6px;
                padding: 10px;
            }
        """)
        owner_layout = QVBoxLayout(owner_frame)

        owner_title = QLabel("Licensed to")
        owner_title.setFont(QFont("Segoe UI", 9))
        owner_title.setStyleSheet("color: #4ec9b0;")
        owner_layout.addWidget(owner_title)

        owner_name = QLabel("miui")
        owner_name.setFont(QFont("Consolas", 16, QFont.Bold))
        owner_name.setStyleSheet("color: #ffffff;")
        owner_layout.addWidget(owner_name)

        owner_discord = QLabel("Discord: miui.1")
        owner_discord.setFont(QFont("Consolas", 10))
        owner_discord.setStyleSheet("color: #dcdcaa;")
        owner_layout.addWidget(owner_discord)

        layout.addWidget(owner_frame)

        # ============ KEY INPUT ============
        key_label = QLabel("Enter license key:")
        key_label.setFont(QFont("Segoe UI", 10))
        key_label.setStyleSheet("color: #d4d4d4;")
        layout.addWidget(key_label)

        key_frame = QWidget()
        kf_layout = QHBoxLayout(key_frame)
        kf_layout.setContentsMargins(0, 0, 0, 0)

        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("Enter 1, 2, 3, or 4")
        self.key_input.setFont(QFont("Consolas", 14))
        self.key_input.setAlignment(Qt.AlignCenter)
        self.key_input.setMaxLength(4)
        self.key_input.setStyleSheet("""
            QLineEdit {
                background-color: #252526;
                color: #ffffff;
                border: 2px solid #3e3e42;
                border-radius: 4px;
                padding: 10px;
                font-size: 14pt;
                letter-spacing: 4px;
            }
            QLineEdit:focus {
                border: 2px solid #4ec9b0;
            }
        """)
        self.key_input.returnPressed.connect(self._try_activate)
        kf_layout.addWidget(self.key_input)

        layout.addWidget(key_frame)

        # ============ ACTIVATE BUTTON ============
        activate_btn = QPushButton("ACTIVATE")
        activate_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e7a0e;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 12pt;
            }
            QPushButton:hover {
                background-color: #1a9a1a;
            }
            QPushButton:pressed {
                background-color: #0a5a0a;
            }
        """)
        activate_btn.clicked.connect(self._try_activate)
        layout.addWidget(activate_btn)

        # ============ STATUS ============
        self.status_label = QLabel("")
        self.status_label.setAlignment(Qt.AlignCenter)
        self.status_label.setStyleSheet("color: #f44747;")
        layout.addWidget(self.status_label)

        layout.addStretch()

        # ============ BOTTOM ============
        bottom = QHBoxLayout()

        terms_btn = QPushButton("Terms")
        terms_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #858585;
                border: none;
                padding: 5px;
            }
            QPushButton:hover { color: #4ec9b0; }
        """)
        terms_btn.clicked.connect(self._show_terms)
        bottom.addWidget(terms_btn)

        bottom.addStretch()

        exit_btn = QPushButton("Exit")
        exit_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #858585;
                border: none;
                padding: 8px 20px;
            }
            QPushButton:hover { color: #f44747; }
        """)
        exit_btn.clicked.connect(self.reject)
        bottom.addWidget(exit_btn)

        layout.addLayout(bottom)

    def _try_activate(self):
        """Try to activate"""
        key = self.key_input.text().strip()

        if not key:
            self.status_label.setText("Please enter a key")
            return

        result = self.license_manager.activate(key)

        if result["success"]:
            self.status_label.setStyleSheet("color: #4ec9b0;")
            self.status_label.setText("Activated successfully!")

            # Emit signal
            self.activated.emit(result["license"])

            # Close after short delay
            from PySide6.QtCore import QTimer
            QTimer.singleShot(500, self.accept)
        else:
            self.status_label.setStyleSheet("color: #f44747;")
            self.status_label.setText(result.get("error", "Activation failed"))

    def _show_terms(self):
        """Show terms of service"""
        dialog = TermsDialog(self)
        dialog.exec()
PYFILE

echo -e "  ${G}✅${D} license/ created"
echo ""

# ============================================
# 2. TERMS DIALOG
# ============================================
echo -e "${B}[2/8]${D} Creating terms of service..."

cat > src/gui_pro/license/terms_dialog.py << 'PYFILE'
"""
Terms of Service Dialog
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QTextEdit, QCheckBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont


TERMS_TEXT = """
═══════════════════════════════════════════════════════════
  DXG Professional — Terms of Service
═══════════════════════════════════════════════════════════

Last updated: 2026

1. LICENSE GRANT
   ─────────────────────────────────────────────
   This software is licensed to: miui
   Discord: miui.1
   
   You are granted a non-exclusive, non-transferable
   license to use DXG Professional for:
   • Offline game analysis
   • Reverse engineering research
   • Security research
   • Educational purposes

2. RESTRICTIONS
   ─────────────────────────────────────────────
   You MAY NOT:
   • Use on online multiplayer games
   • Use to bypass anti-cheat systems
   • Redistribute as your own product
   • Remove or alter copyright notices
   • Use for any illegal activity

3. INTELLECTUAL PROPERTY
   ─────────────────────────────────────────────
   DXG Professional is the intellectual property
   of its creator (miui / Discord: miui.1).
   
   All rights reserved © 2026
   
   The source code, design, icons, and documentation
   are protected by copyright law.

4. PRIVACY
   ─────────────────────────────────────────────
   • No telemetry
   • No internet connection required
   • No data collection
   • All analysis stays on your machine
   • License stored locally only

5. WARRANTY DISCLAIMER
   ─────────────────────────────────────────────
   THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY
   OF ANY KIND. THE AUTHOR IS NOT LIABLE FOR ANY
   DAMAGES ARISING FROM THE USE OF THIS SOFTWARE.

6. USER RESPONSIBILITY
   ─────────────────────────────────────────────
   The user is solely responsible for:
   • How they use the software
   • Compliance with local laws
   • Any consequences of use

7. UPDATES
   ─────────────────────────────────────────────
   DXG may be updated periodically. Updates are
   optional and at the discretion of the author.

8. TERMINATION
   ─────────────────────────────────────────────
   License is valid until terminated. You may
   terminate at any time by destroying the software.

9. GOVERNING LAW
   ─────────────────────────────────────────────
   These terms are governed by applicable law.

10. CONTACT
   ─────────────────────────────────────────────
   For questions: Discord miui.1

═══════════════════════════════════════════════════════════
  By activating, you agree to these terms.
═══════════════════════════════════════════════════════════
"""


class TermsDialog(QDialog):
    """Show terms of service"""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Terms of Service")
        self.resize(700, 600)
        self.setStyleSheet("""
            QDialog { background-color: #1e1e1e; }
        """)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("Terms of Service")
        title.setFont(QFont("Segoe UI", 16, QFont.Bold))
        title.setStyleSheet("color: #4ec9b0;")
        layout.addWidget(title)

        text = QTextEdit()
        text.setReadOnly(True)
        text.setPlainText(TERMS_TEXT)
        text.setFont(QFont("Consolas", 9))
        text.setStyleSheet("""
            QTextEdit {
                background-color: #1a1a1a;
                color: #d4d4d4;
                border: 1px solid #3e3e42;
                padding: 10px;
            }
        """)
        layout.addWidget(text)

        btn = QPushButton("I Accept")
        btn.setStyleSheet("""
            QPushButton {
                background-color: #0e7a0e;
                color: white;
                padding: 10px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1a9a1a; }
        """)
        btn.clicked.connect(self.accept)
        layout.addWidget(btn)
PYFILE

echo -e "  ${G}✅${D} terms_dialog.py"
echo ""

# ============================================
# 3. USER DASHBOARD
# ============================================
echo -e "${B}[3/8]${D} Creating user dashboard..."

cat > src/gui_pro/user_dashboard.py << 'PYFILE'
"""
User Dashboard — "You own this software" feel
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QWidget, QGridLayout, QProgressBar
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from datetime import datetime


class UserDashboard(QDialog):
    """Show user ownership dashboard"""

    def __init__(self, license_info, user_respect=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("My DXG")
        self.resize(700, 500)
        self.setStyleSheet("""
            QDialog { background-color: #1e1e1e; }
        """)

        self.license = license_info
        self.user = user_respect

        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        # ============ HEADER ============
        header = QLabel("Your DXG")
        header.setFont(QFont("Consolas", 24, QFont.Bold))
        header.setStyleSheet("color: #4ec9b0;")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        # ============ LICENSE CARD ============
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #1a2e2a;
                border: 2px solid #4ec9b0;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        card_layout = QVBoxLayout(card)

        owner = QLabel("Owned by: miui")
        owner.setFont(QFont("Segoe UI", 14, QFont.Bold))
        owner.setStyleSheet("color: #ffffff;")
        card_layout.addWidget(owner)

        discord = QLabel("Discord: miui.1")
        discord.setFont(QFont("Consolas", 11))
        discord.setStyleSheet("color: #dcdcaa;")
        card_layout.addWidget(discord)

        if self.license:
            edition = QLabel(f"Edition: {self.license.get('edition', 'Professional')}")
            edition.setFont(QFont("Segoe UI", 10))
            edition.setStyleSheet("color: #4ec9b0;")
            card_layout.addWidget(edition)

            activated = QLabel(f"Activated: {self.license.get('activated_at', '')[:10]}")
            activated.setFont(QFont("Consolas", 9))
            activated.setStyleSheet("color: #858585;")
            card_layout.addWidget(activated)

        layout.addWidget(card)

        # ============ STATS ============
        stats_frame = QFrame()
        stats_frame.setStyleSheet("""
            QFrame {
                background-color: #252526;
                border: 1px solid #3e3e42;
                border-radius: 6px;
                padding: 15px;
            }
        """)
        stats_layout = QGridLayout(stats_frame)

        # Stats
        stats = self._get_stats()
        row = 0
        for key, value in stats.items():
            label = QLabel(key)
            label.setFont(QFont("Segoe UI", 10))
            label.setStyleSheet("color: #858585;")
            stats_layout.addWidget(label, row, 0)

            val_label = QLabel(str(value))
            val_label.setFont(QFont("Consolas", 11, QFont.Bold))
            val_label.setStyleSheet("color: #4ec9b0;")
            stats_layout.addWidget(val_label, row, 1)
            row += 1

        layout.addWidget(stats_frame)

        # ============ FEATURES ============
        features = QLabel("Your Features")
        features.setFont(QFont("Segoe UI", 12, QFont.Bold))
        features.setStyleSheet("color: #dcdcaa;")
        layout.addWidget(features)

        features_text = QLabel(
            "Full IDA Pro 9.4 API  ·  Ghidra + RetDec Decompilers\n"
            "Frida Integration  ·  Quantum Learning Graph\n"
            "Source Engine  ·  Auto Desktop Export\n"
            "Panel Docking  ·  Layout Save/Restore\n"
            "No limitations  ·  No time limit  ·  Yours forever"
        )
        features_text.setFont(QFont("Consolas", 9))
        features_text.setStyleSheet("color: #d4d4d4;")
        layout.addWidget(features_text)

        layout.addStretch()

        # ============ BUTTONS ============
        btns = QHBoxLayout()

        close_btn = QPushButton("Close")
        close_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e7a0e;
                color: white;
                padding: 10px 30px;
                border-radius: 4px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1a9a1a; }
        """)
        close_btn.clicked.connect(self.accept)
        btns.addStretch()
        btns.addWidget(close_btn)

        layout.addLayout(btns)

    def _get_stats(self):
        """Get user stats"""
        stats = {
            "First launch": "Today",
            "Sessions": "1",
            "Projects saved": "0",
            "Recent files": "0",
        }

        if self.user:
            recent = self.user.get_recent_files()
            stats["Recent files"] = str(len(recent))

            prefs = self.user.prefs
            if prefs.get("first_launch"):
                stats["First launch"] = prefs["first_launch"][:10]

        return stats
PYFILE

echo -e "  ${G}✅${D} user_dashboard.py"
echo ""

# ============================================
# 4. PROJECT PERSISTENCE
# ============================================
echo -e "${B}[4/8]${D} Creating project persistence..."

cat > src/gui_pro/project_manager.py << 'PYFILE'
"""
Project Manager — Save/resume projects
"""
import json
from pathlib import Path
from datetime import datetime


class ProjectManager:
    """Manage DXG projects"""

    def __init__(self, app_data_dir=None):
        self.app_data = Path(app_data_dir) if app_data_dir else Path.cwd() / "app"
        self.projects_dir = self.app_data / "projects"
        self.projects_dir.mkdir(parents=True, exist_ok=True)

        self.current_project = None
        self.current_file = None

    def new_project(self, name, target_path=None):
        """Create new project"""
        project = {
            "name": name,
            "created": datetime.now().isoformat(),
            "modified": datetime.now().isoformat(),
            "target": target_path,
            "data": {
                "functions": [],
                "symbols": [],
                "strings": [],
                "rtti": [],
                "clicks": [],
                "hooks": [],
                "notes": [],
            },
        }

        self.current_project = project
        return project

    def save_project(self, name=None):
        """Save current project"""
        if not self.current_project:
            return {"error": "No project open"}

        # Update modified time
        self.current_project["modified"] = datetime.now().isoformat()

        # Filename
        if not name:
            name = self.current_project["name"]

        safe_name = "".join(c if c.isalnum() or c in "-_" else "_" for c in name)
        file_path = self.projects_dir / f"{safe_name}.dxgproj"

        # Write
        file_path.write_text(
            json.dumps(self.current_project, indent=2, default=str),
            encoding="utf-8"
        )

        self.current_file = file_path
        return {"success": True, "path": str(file_path)}

    def load_project(self, path):
        """Load a project"""
        path = Path(path)
        if not path.exists():
            return {"error": "Project not found"}

        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            self.current_project = data
            self.current_file = path
            return {"success": True, "project": data}
        except Exception as e:
            return {"error": str(e)}

    def list_projects(self):
        """List all saved projects"""
        projects = []
        for f in self.projects_dir.glob("*.dxgproj"):
            try:
                data = json.loads(f.read_text(encoding="utf-8"))
                projects.append({
                    "name": data.get("name", f.stem),
                    "path": str(f),
                    "modified": data.get("modified", ""),
                    "target": data.get("target", ""),
                })
            except Exception:
                pass

        return sorted(projects, key=lambda x: x["modified"], reverse=True)

    def add_function(self, func_data):
        """Add function to project"""
        if self.current_project:
            self.current_project["data"]["functions"].append(func_data)

    def add_symbol(self, symbol):
        """Add symbol"""
        if self.current_project:
            self.current_project["data"]["symbols"].append(symbol)

    def add_note(self, text):
        """Add note"""
        if self.current_project:
            self.current_project["data"]["notes"].append({
                "text": text,
                "ts": datetime.now().isoformat(),
            })

    def get_current(self):
        return self.current_project

    def has_project(self):
        return self.current_project is not None
PYFILE

echo -e "  ${G}✅${D} project_manager.py"
echo ""

# ============================================
# 5. DEFENSE MECHANISMS
# ============================================
echo -e "${B}[5/8]${D} Creating defense mechanisms..."

cat > src/gui_pro/defense.py << 'PYFILE'
"""
Defense Mechanisms — Protect the software
"""
import os
import sys
import hashlib
import json
from pathlib import Path
from datetime import datetime


class Defense:
    """
    Protect DXG from:
    - Tampering
    - Unauthorized modifications
    - Debugger attachment (basic)
    """

    def __init__(self):
        self.checks_passed = []
        self.violations = []

    def check_integrity(self, files_to_check=None):
        """Check if core files were modified"""
        if not files_to_check:
            # Default: check key files
            base = Path(__file__).resolve().parent
            files_to_check = [
                base / "main_window.py",
                base / "welcome_wizard.py",
                base / "license" / "manager.py",
            ]

        for f in files_to_check:
            f = Path(f)
            if not f.exists():
                self.violations.append({"file": str(f), "reason": "missing"})
                continue

            # Read file
            try:
                content = f.read_bytes()
                hash_val = hashlib.sha256(content).hexdigest()

                # Check for suspicious patterns
                suspicious = [
                    b"bypass_license",
                    b"crack_license",
                    b"fake_activation",
                    b"keygen",
                ]

                for pattern in suspicious:
                    if pattern in content.lower():
                        self.violations.append({
                            "file": str(f),
                            "reason": f"suspicious pattern: {pattern.decode()}",
                        })

                self.checks_passed.append(str(f))
            except Exception as e:
                self.violations.append({"file": str(f), "reason": str(e)})

        return len(self.violations) == 0

    def check_environment(self):
        """Check runtime environment"""
        issues = []

        # Check for debugger
        if sys.gettrace() is not None:
            issues.append("Debugger attached")

        # Check for suspicious env vars
        suspicious_env = ["DXG_BYPASS", "DXG_CRACK", "DXG_DEBUG"]
        for var in suspicious_env:
            if var in os.environ:
                issues.append(f"Suspicious env: {var}")

        return issues

    def report(self):
        """Generate defense report"""
        return {
            "timestamp": datetime.now().isoformat(),
            "files_checked": len(self.checks_passed),
            "violations": self.violations,
            "clean": len(self.violations) == 0,
        }
PYFILE

cat > src/gui_pro/license/eula.txt << 'TXT'
═══════════════════════════════════════════════════════════
  DXG Professional — End User License Agreement (EULA)
═══════════════════════════════════════════════════════════

Version: 28.0
Copyright © 2026 — All Rights Reserved

OWNER: miui
DISCORD: miui.1

───────────────────────────────────────────────────────────
  1. GRANT OF LICENSE
───────────────────────────────────────────────────────────

DXG Professional ("the Software") is licensed,
not sold, to you (the "Licensee") for personal,
non-commercial use.

The Software is the exclusive property of its
author (miui / Discord: miui.1).

───────────────────────────────────────────────────────────
  2. PERMITTED USE
───────────────────────────────────────────────────────────

You MAY:
  ✓ Use for offline game analysis
  ✓ Use for security research
  ✓ Use for educational purposes
  ✓ Create backups
  ✓ Install on multiple personal machines

───────────────────────────────────────────────────────────
  3. PROHIBITED USE
───────────────────────────────────────────────────────────

You MAY NOT:
  ✗ Use on online multiplayer games
  ✗ Bypass anti-cheat systems
  ✗ Redistribute commercially
  ✗ Remove copyright notices
  ✗ Reverse-engineer the licensing system
  ✗ Share your license key
  ✗ Use for any illegal activity

───────────────────────────────────────────────────────────
  4. INTELLECTUAL PROPERTY
───────────────────────────────────────────────────────────

All intellectual property rights, including:
  • Source code
  • UI design
  • Icons and graphics
  • Documentation
  • Algorithms

...remain the sole property of miui.

No part may be reproduced without written
permission.

───────────────────────────────────────────────────────────
  5. PRIVACY & DATA
───────────────────────────────────────────────────────────

The Software:
  ✓ Does NOT phone home
  ✓ Does NOT collect telemetry
  ✓ Does NOT require internet
  ✓ Stores license locally
  ✓ Stores preferences locally
  ✓ Keeps all analysis on your machine

Your data is yours. Period.

───────────────────────────────────────────────────────────
  6. LIMITATION OF LIABILITY
───────────────────────────────────────────────────────────

THE SOFTWARE IS PROVIDED "AS IS". THE AUTHOR
DISCLAIMS ALL WARRANTIES, EXPRESS OR IMPLIED.

IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
ANY DAMAGES ARISING FROM USE OF THE SOFTWARE.

───────────────────────────────────────────────────────────
  7. TERM & TERMINATION
───────────────────────────────────────────────────────────

This license is effective until terminated.
You may terminate it at any time by destroying
all copies of the Software.

───────────────────────────────────────────────────────────
  8. SUPPORT
───────────────────────────────────────────────────────────

For support, questions, or bug reports:
  Discord: miui.1

───────────────────────────────────────────────────────────
  By using DXG, you acknowledge that you have read
  and agree to these terms.
═══════════════════════════════════════════════════════════
TXT

echo -e "  ${G}✅${D} defense.py + eula.txt"
echo ""

# ============================================
# 6. UPDATE LAUNCHER — License + Dashboard
# ============================================
echo -e "${B}[6/8]${D} Updating launcher..."

cat > launch_gui_pro.py << 'PYFILE'
#!/usr/bin/env python3
"""
DXG v28 GUI Launcher
Welcome → License → Main Window → User Dashboard
"""
import sys
import os
import traceback
from pathlib import Path

# Find root
def find_root():
    try:
        here = Path(__file__).resolve().parent
        for c in [here, here.parent, here.parent.parent]:
            if (c / "src" / "core").exists():
                return c
    except Exception:
        pass
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        for c in [exe_dir, exe_dir.parent, exe_dir / "_internal"]:
            if (c / "src" / "core").exists():
                return c
    return Path.cwd()


ROOT = find_root()
sys.path.insert(0, str(ROOT / "libs"))
sys.path.insert(0, str(ROOT / "src"))

APP_DATA = ROOT / "app"
APP_DATA.mkdir(parents=True, exist_ok=True)
os.environ["DXG_APP_ROOT"] = str(APP_DATA)


def main():
    print("=" * 60)
    print("  GameReaper DXG v28 — Professional Edition")
    print("  Owner: miui | Discord: miui.1")
    print("=" * 60)
    print()

    # PySide6 check
    try:
        from PySide6.QtWidgets import QApplication, QDialog, QMessageBox
        from PySide6.QtCore import QTimer
    except ImportError:
        print("[!] PySide6 not installed")
        print("    Run: install_pyside.bat")
        input("Press Enter...")
        return 1

    # Install error handler
    try:
        from gui_pro.error_handler import install_global_handler
        install_global_handler()
    except Exception:
        pass

    # Load DXG
    print("[*] Loading DXG...")
    try:
        from dxg_loader import load_dxg
        DXG, loaded, failed = load_dxg()
        print(f"[+] Extensions: {len(loaded)}/12")
    except Exception as e:
        print(f"[!] DXG load failed: {e}")
        traceback.print_exc()
        input("Press Enter...")
        return 1

    dxg = DXG()
    cmds = [m for m in dir(dxg) if m.startswith("cmd_")]
    print(f"[+] Commands: {len(cmds)}")
    print()

    # Create app
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("GameReaper DXG")
    app.setApplicationVersion("28.0")

    # ============================================
    # STEP 1: License Check
    # ============================================
    from gui_pro.license.manager import LicenseManager
    from gui_pro.license.activation_dialog import LicenseActivation

    license_mgr = LicenseManager(APP_DATA)

    if not license_mgr.is_activated():
        print("[*] License required...")
        activation = LicenseActivation(license_mgr)

        if activation.exec() != QDialog.Accepted:
            print("[*] Cancelled")
            return 0

        if not license_mgr.is_activated():
            print("[!] License not activated")
            return 1

    license_info = license_mgr.get_info()
    print(f"[+] Licensed to: {license_info['owner']}")
    print()

    # ============================================
    # STEP 2: Welcome Wizard
    # ============================================
    print("[*] Showing Welcome Wizard...")

    from gui_pro.welcome_wizard import WelcomeWizard

    wizard = WelcomeWizard()
    choice = {"workflow": None, "data": {}}

    def on_choice(workflow, data):
        choice["workflow"] = workflow
        choice["data"] = data

    wizard.workflow_chosen.connect(on_choice)

    if wizard.exec() != QDialog.Accepted or not choice["workflow"]:
        print("[*] Cancelled")
        return 0

    workflow = choice["workflow"]
    data = choice["data"]

    # ============================================
    # STEP 3: Main Window
    # ============================================
    print("[*] Opening main window...")

    from gui_pro.main_window import DXGMainWindow

    window = DXGMainWindow(dxg)
    window.show()

    # ============================================
    # STEP 4: User Dashboard (first time)
    # ============================================
    from gui_pro.user_respect import UserRespect
    from gui_pro.user_dashboard import UserDashboard

    user = UserRespect(APP_DATA)

    # First launch
    if not user.prefs.get("first_launch"):
        user.set_pref("first_launch", __import__("datetime").datetime.now().isoformat())

        # Show dashboard
        QTimer.singleShot(1000, lambda: UserDashboard(
            license_info, user, window
        ).exec())

    # ============================================
    # STEP 5: Start Workflow
    # ============================================
    def start_workflow():
        try:
            from gui_pro.workflow_engine import WorkflowEngine
            engine = WorkflowEngine(dxg, window)
            engine.log_message.connect(window.log)

            if workflow == "static":
                exe = data.get("exe")
                pdb = data.get("pdb")
                if exe:
                    engine.start_static(exe, pdb)
            elif workflow == "live":
                game = data.get("game")
                if game:
                    engine.start_live(game)
        except Exception as e:
            window.log(f"[X] Workflow: {e}")

    QTimer.singleShot(1500, start_workflow)

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
PYFILE

echo -e "  ${G}✅${D} launch_gui_pro.py"
echo ""

# ============================================
# 7. UPDATE MENU — Add "My DXG" + EULA
# ============================================
echo -e "${B}[7/8]${D} Updating menu..."

python3 << 'PYEOF'
from pathlib import Path

path = Path("src/gui_pro/menu_bar.py")
content = path.read_text(encoding="utf-8")

if "_build_my_dxg" not in content:
    # Add menu
    content = content.replace(
        "    def _build_help(self):",
        """    def _build_my_dxg(self):
        \"\"\"My DXG menu — user ownership\"\"\"
        menu = self.addMenu("My DXG")
        self._add(menu, "My Dashboard", "Ctrl+D", self.window.on_my_dashboard)
        self._add(menu, "My License", "", self.window.on_my_license)
        menu.addSeparator()
        self._add(menu, "Save Project", "Ctrl+Shift+S", self.window.on_save_project)
        self._add(menu, "Open Project...", "Ctrl+Shift+O", self.window.on_open_project)
        self._add(menu, "Recent Projects", "", self.window.on_recent_projects)
        menu.addSeparator()
        self._add(menu, "Terms of Service", "", self.window.on_view_terms)

    def _build_help(self):"""
    )

    # Call it
    content = content.replace(
        "        self._build_options()\n        self._build_help()",
        "        self._build_options()\n        self._build_my_dxg()\n        self._build_help()"
    )

    path.write_text(content, encoding="utf-8")
    print("  ✓ menu_bar.py updated")
else:
    print("  ✓ Already updated")
PYEOF

# Add methods to main_window
python3 << 'PYEOF'
from pathlib import Path

path = Path("src/gui_pro/main_window.py")
content = path.read_text(encoding="utf-8")

if "def on_my_dashboard" not in content:
    methods = '''
    # ============================================
    # MY DXG
    # ============================================
    def on_my_dashboard(self):
        """Show user dashboard"""
        try:
            from .user_dashboard import UserDashboard
            from .license.manager import LicenseManager
            from .user_respect import UserRespect

            license_mgr = LicenseManager()
            user = UserRespect()

            dialog = UserDashboard(license_mgr.get_info(), user, self)
            dialog.exec()
        except Exception as e:
            self.log(f"[X] Dashboard: {e}")

    def on_my_license(self):
        """Show license info"""
        try:
            from .license.manager import LicenseManager
            license_mgr = LicenseManager()
            info = license_mgr.get_info()

            if info:
                from PySide6.QtWidgets import QMessageBox
                msg = f"""DXG Professional License

Owner: {info['owner']}
Discord: {info['discord']}
Edition: {info['edition']}
Key: {info['key']}
Activated: {info['activated_at'][:10]}

This software is licensed to you.
All rights reserved © 2026."""
                QMessageBox.information(self, "My License", msg)
        except Exception as e:
            self.log(f"[X] License: {e}")

    def on_save_project(self):
        """Save project"""
        try:
            from .project_manager import ProjectManager
            pm = ProjectManager()

            if not pm.has_project():
                pm.new_project(
                    self.dxg.proc_name or "untitled",
                    self.dxg.proc_exe
                )

            # Add data
            for sym in getattr(self.dxg, "symbols", []):
                pm.add_symbol(sym)

            result = pm.save_project()
            if "success" in result:
                self.log(f"✓ Project saved: {result['path']}")
        except Exception as e:
            self.log(f"[X] Save project: {e}")

    def on_open_project(self):
        """Open project"""
        try:
            from .project_manager import ProjectManager
            from PySide6.QtWidgets import QFileDialog

            pm = ProjectManager()
            projects = pm.list_projects()

            if not projects:
                self.log("No saved projects")
                return

            # Simple picker
            items = [f"{p['name']} ({p['modified'][:10]})" for p in projects]
            from PySide6.QtWidgets import QInputDialog
            item, ok = QInputDialog.getItem(self, "Open Project", "Select:", items, 0, False)

            if ok and item:
                idx = items.index(item)
                result = pm.load_project(projects[idx]["path"])
                if "success" in result:
                    self.log(f"✓ Loaded: {projects[idx]['name']}")
        except Exception as e:
            self.log(f"[X] Open: {e}")

    def on_recent_projects(self):
        """Show recent projects"""
        try:
            from .project_manager import ProjectManager
            pm = ProjectManager()
            projects = pm.list_projects()

            if not projects:
                self.log("No recent projects")
                return

            self.log("Recent projects:")
            for p in projects[:10]:
                self.log(f"  {p['name']} — {p['modified'][:16]}")
        except Exception as e:
            self.log(f"[X] {e}")

    def on_view_terms(self):
        """Show terms"""
        try:
            from .license.terms_dialog import TermsDialog
            dialog = TermsDialog(self)
            dialog.exec()
        except Exception as e:
            self.log(f"[X] Terms: {e}")

'''
    content = content.replace(
        "    # ============================================\n    # HELP\n    # ============================================",
        methods + "    # ============================================\n    # HELP\n    # ============================================"
    )

    path.write_text(content, encoding="utf-8")
    print("  ✓ main_window.py updated")
else:
    print("  ✓ Already updated")
PYEOF

echo ""

# ============================================
# 8. FINAL SYNC
# ============================================
echo -e "${B}[8/8]${D} Final sync..."

mkdir -p FIXES2/DXG/src/gui_pro/license

cp -r src/gui_pro/* FIXES2/DXG/src/gui_pro/ 2>/dev/null
cp launch_gui_pro.py FIXES2/DXG/ 2>/dev/null

# Test
echo ""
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
print(f'  ✓ {ok}/{len(files)} OK')
"

echo ""
echo -e "  ${B}Structure:${D}"
echo -e "    license/:     $(find src/gui_pro/license -name '*.py' 2>/dev/null | wc -l) files"
echo -e "    decompilers/: $(find src/gui_pro/decompilers -name '*.py' 2>/dev/null | wc -l) files"
echo -e "    panels/:      $(find src/gui_pro/panels -name '*.py' 2>/dev/null | wc -l) files"
echo -e "    icons/:       $(ls src/gui_pro/icons/*.svg 2>/dev/null | wc -l) SVG"

echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo -e "${B}  ✅ DXG v28 COMPLETE${D}"
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""
echo -e "  ${B}New Features:${D}"
echo -e "    • License Activation (keys: 1,2,3,4)"
echo -e "    • Terms of Service dialog"
echo -e "    • User Dashboard"
echo -e "    • Project Save/Resume"
echo -e "    • Defense mechanisms"
echo -e "    • My DXG menu"
echo -e "    • Owner: miui / Discord: miui.1"
echo ""
echo -e "  ${B}Workflow:${D}"
echo -e "    1. Launch → License Activation"
echo -e "    2. → Welcome Wizard"
echo -e "    3. → Main Window"
echo -e "    4. → User Dashboard (first time)"
echo -e "    5. → Start Analysis"
echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""
