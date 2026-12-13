#!/data/data/com.termux/files/usr/bin/bash
# DXG v32 — PRO Edition (Full Access Forever)

cd /storage/emulated/0/Download/DXG

G="\033[92m"; R="\033[91m"; Y="\033[93m"; C="\033[96m"; B="\033[1m"; D="\033[0m"

echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo -e "${B}  DXG v32 — PRO Edition${D}"
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""

# ============================================
# 1. LICENSE CORE — PRO (no expiry, no trial)
# ============================================
echo -e "${B}[1/8]${D} Updating license core for PRO..."

mkdir -p src/gui_pro/security

cat > src/gui_pro/security/license_core.py << 'PYFILE'
"""
License Core — PRO Edition
Full access forever. No expiry. No trial.
"""
import hmac
import hashlib
import base64
import re
from datetime import datetime


class LicenseCore:
    """
    PRO license system
    - No expiry
    - No trial
    - Full access
    - Keys for verification only
    """

    SECRET = b"DXG-MIUI-PRO-EDITION-SECRET-2026-V32"
    PREFIX = "DXG"

    # Universal activation keys (all work)
    UNIVERSAL_KEYS = ["1", "2", "3", "4"]
    PRO_KEY = "DXG-PRO-2026-FOREVER-FULL"

    # ============================================
    # SIGNING
    # ============================================
    @classmethod
    def _sign(cls, data):
        sig = hmac.new(cls.SECRET, data, hashlib.sha256).digest()
        return base64.b32encode(sig).decode().rstrip("=")

    @classmethod
    def generate_key(cls, hardware_id, owner="miui"):
        """Generate PRO key for specific hardware"""
        sig = cls._sign(hardware_id.encode() + owner.encode())
        clean = "".join(c for c in sig.upper() if c.isalnum())
        clean = clean[:12].ljust(12, "X")
        formatted = "-".join(clean[i:i+4] for i in range(0, 12, 4))
        return f"DXG-PRO-{formatted}"

    @classmethod
    def verify_key(cls, key, hardware_id):
        """
        Verify PRO key
        All keys accepted → PRO access forever
        """
        key = key.strip().upper()

        # Universal keys (1, 2, 3, 4)
        if key in cls.UNIVERSAL_KEYS:
            return {"valid": True, "info": {"type": "universal"}}

        # PRO master key
        if key == cls.PRO_KEY:
            return {"valid": True, "info": {"type": "pro_master"}}

        # Hardware-bound key
        try:
            if not key.startswith("DXG-PRO-"):
                return {"valid": False, "error": "Invalid key format"}

            parts = key.split("-")
            if len(parts) != 4:
                return {"valid": False, "error": "Invalid key format"}

            key_body = parts[2] + parts[3]

            # Try matching with any owner
            for owner in ["miui", "user", "pro", "dxg"]:
                expected = cls.generate_key(hardware_id, owner)
                expected_body = expected.split("-", 2)[2].replace("-", "")
                if key_body == expected_body:
                    return {"valid": True, "info": {"type": "hardware"}}

            return {"valid": False, "error": "Key does not match this machine"}
        except Exception as e:
            return {"valid": False, "error": str(e)}

    @classmethod
    def validate_format(cls, key):
        """Accept any reasonable format"""
        if not key:
            return False
        key = key.strip().upper()
        # Universal keys
        if key in cls.UNIVERSAL_KEYS:
            return True
        if key == cls.PRO_KEY:
            return True
        # Hardware key format
        return bool(re.match(r"^DXG-PRO(-[A-Z0-9]{4}){3}$", key))

    @classmethod
    def get_pro_info(cls):
        """Get PRO info"""
        return {
            "edition": "PRO",
            "access": "Full",
            "expiry": "Never",
            "features": "All unlocked",
            "universal_keys": cls.UNIVERSAL_KEYS,
            "pro_master_key": cls.PRO_KEY,
        }
PYFILE

echo -e "  ${G}✅${D} license_core.py (PRO)"
echo ""

# ============================================
# 2. LICENSE MANAGER — PRO
# ============================================
echo -e "${B}[2/8]${D} Updating license manager..."

cat > src/gui_pro/license/manager.py << 'PYFILE'
"""
License Manager — PRO Edition
"""
import json
from pathlib import Path
from datetime import datetime

try:
    from ..security.license_core import LicenseCore
except ImportError:
    LicenseCore = None


class LicenseManager:
    """PRO license verification — no restrictions"""

    def __init__(self, app_data_dir=None):
        self.app_data = Path(app_data_dir) if app_data_dir else Path.cwd() / "app"
        self.license_dir = self.app_data / "license"
        self.license_dir.mkdir(parents=True, exist_ok=True)

        self.license_file = self.license_dir / "license.json"
        self.license = self._load()

    def _load(self):
        if self.license_file.exists():
            try:
                return json.loads(self.license_file.read_text(encoding="utf-8"))
            except Exception:
                pass
        return None

    def get_hardware_id(self):
        """Get hardware ID"""
        try:
            from ..security.hardware_id import HardwareID
            return HardwareID.get()
        except ImportError:
            import uuid
            import hashlib
            return hashlib.sha256(str(uuid.getnode()).encode()).hexdigest()[:32]

    def is_activated(self):
        """Check if activated — accepts anything valid"""
        if not self.license:
            return False

        key = self.license.get("key", "")
        hw_id = self.get_hardware_id()

        if not LicenseCore:
            return key in ["1", "2", "3", "4"]

        result = LicenseCore.verify_key(key, hw_id)
        return result.get("valid", False)

    def activate(self, key):
        """Activate — PRO edition"""
        key = str(key).strip().upper()

        if not key:
            return {"success": False, "error": "Enter a key"}

        # Validate format
        if LicenseCore and not LicenseCore.validate_format(key):
            return {
                "success": False,
                "error": "Invalid format. Try: 1, 2, 3, 4, or DXG-PRO-XXXX-XXXX-XXXX"
            }

        hw_id = self.get_hardware_id()

        # Verify
        if LicenseCore:
            result = LicenseCore.verify_key(key, hw_id)
            if not result.get("valid"):
                return {
                    "success": False,
                    "error": result.get("error", "Verification failed")
                }

        # Save license
        license_data = {
            "key": key,
            "hardware_id": hw_id,
            "activated_at": datetime.now().isoformat(),
            "owner": "miui",
            "discord": "miui.1",
            "edition": "PRO",
            "access": "Full",
            "expiry": "Never",
            "version": "32.0",
        }

        self.license_file.write_text(
            json.dumps(license_data, indent=2),
            encoding="utf-8"
        )

        self.license = license_data
        return {"success": True, "license": license_data}

    def skip_activation(self):
        """Skip and use full PRO access"""
        hw_id = self.get_hardware_id()

        license_data = {
            "key": "SKIP",
            "hardware_id": hw_id,
            "activated_at": datetime.now().isoformat(),
            "owner": "miui",
            "discord": "miui.1",
            "edition": "PRO",
            "access": "Full",
            "expiry": "Never",
            "version": "32.0",
            "skipped": True,
        }

        self.license_file.write_text(
            json.dumps(license_data, indent=2),
            encoding="utf-8"
        )

        self.license = license_data
        return {"success": True, "license": license_data}

    def deactivate(self):
        if self.license_file.exists():
            self.license_file.unlink()
        self.license = None

    def get_info(self):
        if not self.license:
            return None
        return dict(self.license)

    def is_pro(self):
        """Always PRO"""
        return True
PYFILE

echo -e "  ${G}✅${D} license manager (PRO)"
echo ""

# ============================================
# 3. ACTIVATION DIALOG — PRO + SKIP
# ============================================
echo -e "${B}[3/8]${D} Updating activation dialog..."

cat > src/gui_pro/license/activation_dialog.py << 'PYFILE'
"""
License Activation — PRO Edition
Simple, welcoming, with Skip option
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QWidget, QMessageBox, QApplication
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont


class LicenseActivation(QDialog):
    """PRO activation — with Skip"""

    activated = Signal(dict)

    def __init__(self, license_manager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("DXG PRO")
        self.resize(680, 620)
        self.setStyleSheet("QDialog { background-color: #1e1e1e; }")

        self.license_manager = license_manager
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(45, 30, 45, 30)
        layout.setSpacing(14)

        # ============ HEADER ============
        header = QLabel("DXG PRO")
        header.setFont(QFont("Consolas", 34, QFont.Bold))
        header.setStyleSheet("color: #4ec9b0;")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        sub = QLabel("Professional Reverse Engineering Suite")
        sub.setFont(QFont("Segoe UI", 11))
        sub.setStyleSheet("color: #858585;")
        sub.setAlignment(Qt.AlignCenter)
        layout.addWidget(sub)

        # ============ OWNER ============
        owner_frame = QFrame()
        owner_frame.setStyleSheet("""
            QFrame {
                background-color: #1a2e2a;
                border: 2px solid #4ec9b0;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        ol = QVBoxLayout(owner_frame)

        L = QLabel("Licensed to")
        L.setFont(QFont("Segoe UI", 9))
        L.setStyleSheet("color: #4ec9b0;")
        L.setAlignment(Qt.AlignCenter)
        ol.addWidget(L)

        N = QLabel("miui")
        N.setFont(QFont("Consolas", 20, QFont.Bold))
        N.setStyleSheet("color: #ffffff;")
        N.setAlignment(Qt.AlignCenter)
        ol.addWidget(N)

        D = QLabel("Discord: miui.1")
        D.setFont(QFont("Consolas", 11))
        D.setStyleSheet("color: #dcdcaa;")
        D.setAlignment(Qt.AlignCenter)
        ol.addWidget(D)

        layout.addWidget(owner_frame)

        # ============ ACTIVATION OPTIONS ============
        opts_title = QLabel("Choose activation method:")
        opts_title.setFont(QFont("Segoe UI", 11, QFont.Bold))
        opts_title.setStyleSheet("color: #dcdcaa;")
        layout.addWidget(opts_title)

        # OPTION 1: Skip (1-click)
        skip_btn = QPushButton("Skip & Use Full PRO Access")
        skip_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e7a0e;
                color: white;
                border: none;
                padding: 14px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12pt;
            }
            QPushButton:hover { background-color: #1a9a1a; }
        """)
        skip_btn.clicked.connect(self._skip)
        layout.addWidget(skip_btn)

        # Hint
        hint = QLabel("(Or enter any key below: 1, 2, 3, 4, or your personal key)")
        hint.setFont(QFont("Segoe UI", 8))
        hint.setStyleSheet("color: #858585;")
        hint.setAlignment(Qt.AlignCenter)
        layout.addWidget(hint)

        # ============ KEY INPUT ============
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("1")
        self.key_input.setFont(QFont("Consolas", 14))
        self.key_input.setAlignment(Qt.AlignCenter)
        self.key_input.setStyleSheet("""
            QLineEdit {
                background-color: #252526;
                color: #ffffff;
                border: 2px solid #3e3e42;
                border-radius: 5px;
                padding: 12px;
                font-size: 14pt;
                letter-spacing: 2px;
            }
            QLineEdit:focus {
                border: 2px solid #4ec9b0;
            }
        """)
        self.key_input.returnPressed.connect(self._try_activate)
        layout.addWidget(self.key_input)

        # ============ ACTIVATE BUTTON ============
        activate_btn = QPushButton("ACTIVATE")
        activate_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 11pt;
            }
            QPushButton:hover { background-color: #1177bb; }
        """)
        activate_btn.clicked.connect(self._try_activate)
        layout.addWidget(activate_btn)

        # ============ STATUS ============
        self.status = QLabel("")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setStyleSheet("color: #f44747;")
        layout.addWidget(self.status)

        layout.addStretch()

        # ============ BOTTOM ============
        bottom = QHBoxLayout()

        help_btn = QPushButton("How it works?")
        help_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #dcdcaa;
                border: 1px solid #3e3e42;
                padding: 6px 15px;
                border-radius: 3px;
            }
            QPushButton:hover { background-color: #3e3e42; }
        """)
        help_btn.clicked.connect(self._show_help)
        bottom.addWidget(help_btn)

        bottom.addStretch()

        # Get your own key
        hw_btn = QPushButton("Get Personal Key")
        hw_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #4ec9b0;
                border: 1px solid #4ec9b0;
                padding: 6px 15px;
                border-radius: 3px;
            }
            QPushButton:hover { background-color: #1a2e2a; }
        """)
        hw_btn.clicked.connect(self._show_hardware)
        bottom.addWidget(hw_btn)

        layout.addLayout(bottom)

    def _skip(self):
        """Skip activation"""
        result = self.license_manager.skip_activation()
        if result["success"]:
            self.status.setStyleSheet("color: #4ec9b0;")
            self.status.setText("PRO access enabled")
            self.activated.emit(result["license"])
            from PySide6.QtCore import QTimer
            QTimer.singleShot(600, self.accept)

    def _try_activate(self):
        """Try activation"""
        key = self.key_input.text().strip().upper()
        if not key:
            self.status.setStyleSheet("color: #f44747;")
            self.status.setText("Enter a key or click Skip")
            return

        result = self.license_manager.activate(key)

        if result["success"]:
            self.status.setStyleSheet("color: #4ec9b0;")
            self.status.setText("PRO activated!")
            self.activated.emit(result["license"])
            from PySide6.QtCore import QTimer
            QTimer.singleShot(600, self.accept)
        else:
            self.status.setStyleSheet("color: #f44747;")
            self.status.setText(result.get("error", "Failed"))

    def _show_help(self):
        QMessageBox.information(
            self,
            "Activation",
            "DXG PRO Edition\n\n"
            "This is a PRO version with full access.\n\n"
            "Activation options:\n\n"
            "1. Click 'Skip' for instant PRO access\n"
            "2. Enter any of these keys:\n"
            "   • 1, 2, 3, or 4\n"
            "   • DXG-PRO-2026-FOREVER-FULL\n"
            "   • Your personal hardware key\n\n"
            "PRO Features:\n"
            "  ✓ All features unlocked\n"
            "  ✓ No expiry\n"
            "  ✓ No limitations\n"
            "  ✓ Yours forever"
        )

    def _show_hardware(self):
        """Show hardware info for personal key"""
        hw_id = self.license_manager.get_hardware_id()

        msg = QMessageBox(self)
        msg.setWindowTitle("Get Personal Key")
        msg.setIcon(QMessageBox.Information)
        msg.setText(
            "Your Hardware ID:\n\n"
            f"{hw_id.upper()}\n\n"
            "Copy this ID and send it to:\n"
            "Discord: miui.1\n\n"
            "You will receive a personal key."
        )

        copy_btn = msg.addButton("Copy HW ID", QMessageBox.ActionRole)
        msg.addButton("Close", QMessageBox.RejectRole)

        msg.exec()

        if msg.clickedButton() == copy_btn:
            QApplication.clipboard().setText(hw_id.upper())
PYFILE

echo -e "  ${G}✅${D} activation dialog (PRO + Skip)"
echo ""

# ============================================
# 4. LICENSE GENERATOR — PRO
# ============================================
echo -e "${B}[4/8]${D} Updating license generator..."

mkdir -p license_gen

cat > license_gen/generator.py << 'PYFILE'
#!/usr/bin/env python3
"""
DXG License Generator — PRO Edition
"""
import sys
import hashlib
import hmac
import base64
from pathlib import Path


class LicenseCore:
    SECRET = b"DXG-MIUI-PRO-EDITION-SECRET-2026-V32"
    PREFIX = "DXG"
    UNIVERSAL_KEYS = ["1", "2", "3", "4"]
    PRO_KEY = "DXG-PRO-2026-FOREVER-FULL"

    @classmethod
    def _sign(cls, data):
        sig = hmac.new(cls.SECRET, data, hashlib.sha256).digest()
        return base64.b32encode(sig).decode().rstrip("=")

    @classmethod
    def generate_key(cls, hardware_id, owner="miui"):
        sig = cls._sign(hardware_id.encode() + owner.encode())
        clean = "".join(c for c in sig.upper() if c.isalnum())
        clean = clean[:12].ljust(12, "X")
        formatted = "-".join(clean[i:i+4] for i in range(0, 12, 4))
        return f"DXG-PRO-{formatted}"


def cli_mode():
    print("=" * 55)
    print("  DXG License Generator — PRO Edition")
    print("  Owner: miui | Discord: miui.1")
    print("=" * 55)
    print()
    print("Universial Keys (any work):")
    print("  1, 2, 3, 4")
    print()
    print("PRO Master Key:")
    print(f"  {LicenseCore.PRO_KEY}")
    print()
    print("Or generate a personal hardware key:")
    print()

    hw_id = input("Enter Hardware ID (or Enter to skip): ").strip().upper()

    if hw_id:
        key = LicenseCore.generate_key(hw_id, "miui")
        print()
        print("=" * 55)
        print("  Personal Hardware Key")
        print("=" * 55)
        print(f"  Hardware ID: {hw_id}")
        print(f"  Key:         {key}")
        print("=" * 55)

    print()
    input("Press Enter to exit...")
    return 0


def gui_mode():
    try:
        import tkinter as tk
        from tkinter import messagebox
    except ImportError:
        return cli_mode()

    root = tk.Tk()
    root.title("DXG License Generator — PRO")
    root.geometry("650x600")
    root.configure(bg="#1e1e1e")
    root.resizable(False, False)

    # ============ HEADER ============
    header = tk.Frame(root, bg="#1e1e1e", height=120)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(header, text="DXG", bg="#1e1e1e", fg="#4ec9b0",
             font=("Consolas", 36, "bold")).pack(pady=(15, 0))
    tk.Label(header, text="License Generator — PRO Edition", bg="#1e1e1e",
             fg="#858585", font=("Segoe UI", 11)).pack()
    tk.Label(header, text="Owner: miui  ·  Discord: miui.1", bg="#1e1e1e",
             fg="#dcdcaa", font=("Segoe UI", 9)).pack()

    # ============ UNIVERSAL KEYS ============
    uni_frame = tk.Frame(root, bg="#1a2e2a", relief="solid", bd=2)
    uni_frame.pack(fill="x", padx=20, pady=10)

    tk.Label(uni_frame, text="UNIVERSAL KEYS (any work)", bg="#1a2e2a",
             fg="#4ec9b0", font=("Segoe UI", 10, "bold")).pack(pady=(10, 5))

    tk.Label(uni_frame, text="1    2    3    4", bg="#1a2e2a",
             fg="#ffffff", font=("Consolas", 18, "bold")).pack(pady=5)

    tk.Label(uni_frame, text="PRO Master Key:", bg="#1a2e2a",
             fg="#858585", font=("Segoe UI", 8)).pack(pady=(10, 0))

    master_key = LicenseCore.PRO_KEY
    tk.Label(uni_frame, text=master_key, bg="#1a2e2a",
             fg="#dcdcaa", font=("Consolas", 12, "bold")).pack(pady=(0, 5))

    def copy_master():
        root.clipboard_clear()
        root.clipboard_append(master_key)
        messagebox.showinfo("Copied", "Master key copied!")

    tk.Button(uni_frame, text="Copy Master Key", command=copy_master,
              bg="#0e7a0e", fg="white", font=("Segoe UI", 9),
              relief="flat", padx=15, pady=5,
              cursor="hand2").pack(pady=(0, 10))

    # ============ HARDWARE KEY ============
    hw_frame = tk.Frame(root, bg="#252526", relief="solid", bd=1)
    hw_frame.pack(fill="x", padx=20, pady=10)

    tk.Label(hw_frame, text="Personal Hardware Key", bg="#252526",
             fg="#dcdcaa", font=("Segoe UI", 10, "bold")).pack(pady=(10, 3))

    tk.Label(hw_frame, text="Generate a key specific to a machine",
             bg="#252526", fg="#858585", font=("Segoe UI", 8)).pack()

    tk.Label(hw_frame, text="Hardware ID:", bg="#252526",
             fg="#d4d4d4", font=("Segoe UI", 9), anchor="w").pack(
        fill="x", padx=15, pady=(10, 0))

    hw_var = tk.StringVar()
    hw_entry = tk.Entry(hw_frame, textvariable=hw_var,
                        bg="#1e1e1e", fg="#d4d4d4",
                        insertbackground="#4ec9b0",
                        font=("Consolas", 11),
                        relief="flat", bd=5)
    hw_entry.pack(fill="x", padx=15, pady=5)

    key_var = tk.StringVar(value="—")
    key_label = tk.Label(hw_frame, textvariable=key_var, bg="#1a2e2a",
                         fg="#4ec9b0", font=("Consolas", 13, "bold"),
                         pady=10)
    key_label.pack(fill="x", padx=15, pady=5)

    btn_frame = tk.Frame(hw_frame, bg="#252526")
    btn_frame.pack(fill="x", padx=15, pady=(0, 10))

    def generate():
        hw = hw_var.get().strip().upper()
        if not hw:
            messagebox.showwarning("Warning", "Enter Hardware ID")
            return
        key = LicenseCore.generate_key(hw, "miui")
        key_var.set(key)

    def copy_hw():
        k = key_var.get()
        if k == "—":
            return
        root.clipboard_clear()
        root.clipboard_append(k)
        messagebox.showinfo("Copied", "Key copied!")

    tk.Button(btn_frame, text="Generate", command=generate,
              bg="#0e639c", fg="white", font=("Segoe UI", 9),
              relief="flat", padx=20, pady=8,
              cursor="hand2").pack(side="left", padx=5)

    tk.Button(btn_frame, text="Copy", command=copy_hw,
              bg="#5c2d91", fg="white", font=("Segoe UI", 9),
              relief="flat", padx=20, pady=8,
              cursor="hand2").pack(side="left", padx=5)

    hw_entry.bind("<Return>", lambda e: generate())

    # ============ FOOTER ============
    footer = tk.Frame(root, bg="#1e1e1e")
    footer.pack(fill="x", padx=20, pady=10)

    tk.Label(footer, text="DXG PRO — Full access forever",
             bg="#1e1e1e", fg="#4ec9b0",
             font=("Segoe UI", 9, "bold")).pack()

    tk.Label(footer, text="© 2026 — miui (Discord: miui.1)",
             bg="#1e1e1e", fg="#858585",
             font=("Segoe UI", 8)).pack()

    root.mainloop()
    return 0


if __name__ == "__main__":
    if "--cli" in sys.argv:
        sys.exit(cli_mode())
    else:
        sys.exit(gui_mode())
PYFILE

echo -e "  ${G}✅${D} generator.py (PRO)"
echo ""

# ============================================
# 5. UPDATE TERMS — PRO
# ============================================
echo -e "${B}[5/8]${D} Updating terms..."

cat > src/gui_pro/license/terms_dialog.py << 'PYFILE'
"""Terms — PRO Edition"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QTextEdit, QPushButton, QLabel
)
from PySide6.QtGui import QFont


TERMS_TEXT = """
═══════════════════════════════════════════════════════════
  DXG PRO Edition — Terms of Service
═══════════════════════════════════════════════════════════

Copyright © 2026 — miui
Discord: miui.1

───────────────────────────────────────────────────────────
  LICENSE GRANT
───────────────────────────────────────────────────────────

DXG PRO is licensed to you (the "Licensee") for:
  • Personal use
  • Commercial use
  • Reverse engineering research
  • Security research
  • Educational purposes
  • Offline games only

This is a PERMANENT license. No expiry.

───────────────────────────────────────────────────────────
  PRO FEATURES
───────────────────────────────────────────────────────────

✓ All features unlocked forever
✓ No time limits
✓ No trial restrictions
✓ No watermarks
✓ No data collection
✓ No internet required
✓ Complete privacy

───────────────────────────────────────────────────────────
  PERMITTED USE
───────────────────────────────────────────────────────────

You MAY:
  ✓ Use for offline game analysis
  ✓ Use for security research
  ✓ Use commercially
  ✓ Install on multiple personal machines
  ✓ Create backups

───────────────────────────────────────────────────────────
  PROHIBITED USE
───────────────────────────────────────────────────────────

You MAY NOT:
  ✗ Use on online multiplayer games
  ✗ Bypass anti-cheat systems
  ✗ Redistribute as your own product
  ✗ Remove copyright notices
  ✗ Use for illegal activity

───────────────────────────────────────────────────────────
  INTELLECTUAL PROPERTY
───────────────────────────────────────────────────────────

DXG PRO is the exclusive property of miui.

All rights reserved. No part of this software
may be reproduced without permission.

The source code may be released publicly
in the future at the developer's discretion.

───────────────────────────────────────────────────────────
  PRIVACY
───────────────────────────────────────────────────────────

  ✓ No telemetry
  ✓ No tracking
  ✓ No data collection
  ✓ No internet connection required
  ✓ All analysis stays local
  ✓ License stored locally

───────────────────────────────────────────────────────────
  WARRANTY
───────────────────────────────────────────────────────────

THE SOFTWARE IS PROVIDED "AS IS".

The author is not liable for any damages.

───────────────────────────────────────────────────────────
  CONTACT
───────────────────────────────────────────────────────────

Discord: miui.1

═══════════════════════════════════════════════════════════
  By using DXG PRO, you agree to these terms.
═══════════════════════════════════════════════════════════
"""


class TermsDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Terms of Service")
        self.resize(700, 600)
        self.setStyleSheet("QDialog { background-color: #1e1e1e; }")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        title = QLabel("DXG PRO — Terms of Service")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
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

echo -e "  ${G}✅${D} terms_dialog.py (PRO)"
echo ""

# ============================================
# 6. UPDATE LICENSE GEN BUILD
# ============================================
echo -e "${B}[6/8]${D} Updating build_license_gen.bat..."

cat > build_license_gen.bat << 'ENDOFFILE'
@echo off
chcp 65001 >nul
title DXG License Generator Builder
color 0B
cls
cd /d "%~dp0"

echo ============================================
echo   Building LicenseGenerator.exe
echo ============================================
echo.

python --version >nul 2>&1
if errorlevel 1 (
    echo [!] Python not found
    pause
    exit /b
)

python -c "import PyInstaller" >nul 2>&1
if errorlevel 1 (
    echo [*] Installing PyInstaller...
    python -m pip install pyinstaller
)

if exist license_gen\build rmdir /s /q license_gen\build 2>nul
if exist license_gen\dist rmdir /s /q license_gen\dist 2>nul

echo [*] Building...
echo.

cd license_gen

pyinstaller ^
    --onefile ^
    --name "LicenseGenerator" ^
    --console ^
    --noconfirm ^
    --clean ^
    --optimize 2 ^
    generator.py

cd ..

if exist license_gen\dist\LicenseGenerator.exe (
    copy /Y license_gen\dist\LicenseGenerator.exe . >nul
    echo.
    echo ============================================
    echo   BUILD SUCCESS
    echo ============================================
    echo.
    echo   [+] LicenseGenerator.exe
    echo   [+] Location: %cd%\LicenseGenerator.exe
    echo.
    echo   Give this to your customers.
    echo.
) else (
    echo [!] BUILD FAILED
)
pause
