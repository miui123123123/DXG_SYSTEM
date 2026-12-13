#!/data/data/com.termux/files/usr/bin/bash
# DXG v31 — Beta Edition (Free Public Beta)

cd /storage/emulated/0/Download/DXG

G="\033[92m"; R="\033[91m"; Y="\033[93m"; C="\033[96m"; B="\033[1m"; D="\033[0m"

echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo -e "${B}  DXG v31 — Free Beta Edition${D}"
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""

# ============================================
# 1. UPDATE LICENSE CORE — BETA MODE
# ============================================
echo -e "${B}[1/6]${D} Updating license core for Beta..."

cat > src/gui_pro/security/license_core.py << 'PYFILE'
"""
License Core — Beta Edition
Public free beta with time limit
"""
import hmac
import hashlib
import base64
import json
from datetime import datetime, timedelta


class LicenseCore:
    """
    Beta license system
    - Free public beta key
    - Hardware-bound keys (for tracking)
    - Time-limited (forces users to update)
    """

    SECRET = b"DXG-MIUI-2026-BETA-EDITION-SECRET-V31"
    PREFIX = "DXG"

    # ============================================
    # BETA INFO
    # ============================================
    BETA_VERSION = "31.0"
    BETA_START = "2026-01-01"
    BETA_END = "2026-12-31"  # Beta expires
    BETA_FREE_KEY = "DXG-BETA-2026-FREE-OPEN"

    @classmethod
    def is_beta_expired(cls):
        """Check if beta period ended"""
        try:
            end = datetime.fromisoformat(cls.BETA_END)
            return datetime.now() > end
        except Exception:
            return False

    @classmethod
    def beta_days_left(cls):
        """Days until beta ends"""
        try:
            end = datetime.fromisoformat(cls.BETA_END)
            delta = end - datetime.now()
            return max(0, delta.days)
        except Exception:
            return 0

    # ============================================
    # SIGNING
    # ============================================
    @classmethod
    def _sign(cls, data):
        sig = hmac.new(cls.SECRET, data, hashlib.sha256).digest()
        return base64.b32encode(sig).decode().rstrip("=")

    @classmethod
    def generate_key(cls, hardware_id, owner="user"):
        """Generate beta key for specific hardware"""
        sig = cls._sign(hardware_id.encode() + owner.encode())
        clean = "".join(c for c in sig.upper() if c.isalnum())
        clean = clean[:12].ljust(12, "X")
        formatted = "-".join(clean[i:i+4] for i in range(0, 12, 4))
        return f"DXG-BETA-{formatted}"

    @classmethod
    def verify_key(cls, key, hardware_id):
        """Verify beta key"""
        key = key.strip().upper()

        # Free public key (always works during beta)
        if key == cls.BETA_FREE_KEY:
            if cls.is_beta_expired():
                return {"valid": False, "error": "Beta period ended"}
            return {"valid": True, "info": {"type": "beta_free"}}

        # Hardware-bound key
        try:
            parts = key.split("-")
            if len(parts) != 4 or parts[0] != "DXG" or parts[1] != "BETA":
                return {"valid": False, "error": "Invalid key format"}

            key_body = "".join(parts[2:])

            # Try matching
            for owner in ["user", "miui", "beta"]:
                expected = cls.generate_key(hardware_id, owner)
                expected_body = expected.split("-", 2)[2].replace("-", "")
                if key_body == expected_body:
                    if cls.is_beta_expired():
                        return {"valid": False, "error": "Beta period ended"}
                    return {"valid": True, "info": {"type": "beta_hw"}}

            return {"valid": False, "error": "Key does not match this machine"}
        except Exception as e:
            return {"valid": False, "error": str(e)}

    @classmethod
    def validate_format(cls, key):
        """Validate key format"""
        if not key:
            return False
        key = key.strip().upper()
        if key == cls.BETA_FREE_KEY:
            return True
        import re
        return bool(re.match(r"^DXG-BETA(-[A-Z0-9]{4}){3}$", key))

    @classmethod
    def get_beta_info(cls):
        """Get beta info"""
        return {
            "version": cls.BETA_VERSION,
            "start": cls.BETA_START,
            "end": cls.BETA_END,
            "free_key": cls.BETA_FREE_KEY,
            "days_left": cls.beta_days_left(),
            "is_expired": cls.is_beta_expired(),
        }
PYFILE

echo -e "  ${G}✅${D} license_core.py updated"
echo ""

# ============================================
# 2. UPDATE LICENSE MANAGER
# ============================================
echo -e "${B}[2/6]${D} Updating license manager..."

cat > src/gui_pro/license/manager.py << 'PYFILE'
"""
License Manager — Beta Edition
"""
import json
from pathlib import Path
from datetime import datetime

try:
    from ..security.license_core import LicenseCore
except ImportError:
    LicenseCore = None


class LicenseManager:
    """Beta license verification"""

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
        """Check activation"""
        if not self.license:
            return False
        if LicenseCore and LicenseCore.is_beta_expired():
            return False

        key = self.license.get("key", "")
        hw_id = self.get_hardware_id()

        if not LicenseCore:
            return key in ["1", "2", "3", "4"]

        result = LicenseCore.verify_key(key, hw_id)
        return result.get("valid", False)

    def activate(self, key):
        """Activate"""
        key = str(key).strip().upper()

        if LicenseCore and not LicenseCore.validate_format(key):
            return {
                "success": False,
                "error": "Invalid key format"
            }

        hw_id = self.get_hardware_id()

        if LicenseCore:
            result = LicenseCore.verify_key(key, hw_id)
            if not result.get("valid"):
                return {
                    "success": False,
                    "error": result.get("error", "Invalid key")
                }

        # Save
        license_data = {
            "key": key,
            "hardware_id": hw_id,
            "activated_at": datetime.now().isoformat(),
            "owner": "miui",
            "discord": "miui.1",
            "edition": "Beta",
            "version": "31.0",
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
PYFILE

echo -e "  ${G}✅${D} license manager updated"
echo ""

# ============================================
# 3. UPDATE LICENSE GENERATOR
# ============================================
echo -e "${B}[3/6]${D} Updating license generator..."

cat > license_gen/generator.py << 'PYFILE'
#!/usr/bin/env python3
"""
DXG License Generator — Beta Edition
"""
import sys
import hashlib
import hmac
import base64
from pathlib import Path


# ============================================
# LICENSE CORE (embedded)
# ============================================
class LicenseCore:
    SECRET = b"DXG-MIUI-2026-BETA-EDITION-SECRET-V31"
    PREFIX = "DXG"

    BETA_VERSION = "31.0"
    BETA_END = "2026-12-31"
    BETA_FREE_KEY = "DXG-BETA-2026-FREE-OPEN"

    @classmethod
    def _sign(cls, data):
        sig = hmac.new(cls.SECRET, data, hashlib.sha256).digest()
        return base64.b32encode(sig).decode().rstrip("=")

    @classmethod
    def generate_key(cls, hardware_id, owner="user"):
        sig = cls._sign(hardware_id.encode() + owner.encode())
        clean = "".join(c for c in sig.upper() if c.isalnum())
        clean = clean[:12].ljust(12, "X")
        formatted = "-".join(clean[i:i+4] for i in range(0, 12, 4))
        return f"DXG-BETA-{formatted}"


# ============================================
# CLI MODE
# ============================================
def cli_mode():
    print("=" * 55)
    print("  DXG License Generator — Beta Edition")
    print("  Owner: miui | Discord: miui.1")
    print("=" * 55)
    print()

    print("BETA FREE KEY (works anywhere):")
    print(f"  {LicenseCore.BETA_FREE_KEY}")
    print()
    print("Or generate a hardware-bound key:")
    print()

    hw_id = input("Enter Hardware ID (or Enter to skip): ").strip().upper()

    if hw_id:
        key = LicenseCore.generate_key(hw_id, "user")
        print()
        print("=" * 55)
        print("  Hardware-Bound Key")
        print("=" * 55)
        print(f"  Hardware ID: {hw_id}")
        print(f"  Key:         {key}")
        print("=" * 55)
    print()
    print("Beta ends: " + LicenseCore.BETA_END)
    print()

    input("Press Enter to exit...")
    return 0


# ============================================
# GUI MODE
# ============================================
def gui_mode():
    try:
        import tkinter as tk
        from tkinter import ttk, messagebox
    except ImportError:
        return cli_mode()

    root = tk.Tk()
    root.title("DXG License Generator — Beta")
    root.geometry("650x550")
    root.configure(bg="#1e1e1e")
    root.resizable(False, False)

    # ============ HEADER ============
    header = tk.Frame(root, bg="#1e1e1e", height=120)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(header, text="DXG", bg="#1e1e1e", fg="#4ec9b0",
             font=("Consolas", 36, "bold")).pack(pady=(20, 0))
    tk.Label(header, text="License Generator — Beta Edition", bg="#1e1e1e",
             fg="#858585", font=("Segoe UI", 11)).pack()

    # ============ BETA INFO ============
    beta_frame = tk.Frame(root, bg="#1a2e2a", relief="solid", bd=1)
    beta_frame.pack(fill="x", padx=20, pady=10)

    tk.Label(beta_frame, text="FREE BETA ACCESS", bg="#1a2e2a",
             fg="#4ec9b0", font=("Segoe UI", 10, "bold")).pack(pady=(10, 5))

    tk.Label(beta_frame, text="Beta is free for everyone until 2026-12-31",
             bg="#1a2e2a", fg="#d4d4d4", font=("Segoe UI", 9)).pack()

    # Show free key
    tk.Label(beta_frame, text="Universal Beta Key:", bg="#1a2e2a",
             fg="#858585", font=("Segoe UI", 8)).pack(pady=(10, 0))

    free_key = LicenseCore.BETA_FREE_KEY
    free_label = tk.Label(beta_frame, text=free_key, bg="#1a2e2a",
                          fg="#dcdcaa", font=("Consolas", 14, "bold"))
    free_label.pack(pady=(0, 5))

    def copy_free():
        root.clipboard_clear()
        root.clipboard_append(free_key)
        messagebox.showinfo("Copied", "Free key copied!")

    tk.Button(beta_frame, text="Copy Free Key", command=copy_free,
              bg="#0e7a0e", fg="white", font=("Segoe UI", 9),
              relief="flat", padx=15, pady=5,
              cursor="hand2").pack(pady=(0, 10))

    # ============ HARDWARE KEY ============
    hw_frame = tk.Frame(root, bg="#252526", relief="solid", bd=1)
    hw_frame.pack(fill="x", padx=20, pady=10)

    tk.Label(hw_frame, text="Or Generate Hardware-Bound Key", bg="#252526",
             fg="#dcdcaa", font=("Segoe UI", 10, "bold")).pack(pady=(10, 5))

    tk.Label(hw_frame, text="Hardware-bound keys work on ONE machine only.",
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

    # Output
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
        key = LicenseCore.generate_key(hw, "user")
        key_var.set(key)

    def copy_hw_key():
        k = key_var.get()
        if k == "—":
            messagebox.showwarning("Warning", "Generate first")
            return
        root.clipboard_clear()
        root.clipboard_append(k)
        messagebox.showinfo("Copied", "Key copied!")

    tk.Button(btn_frame, text="Generate", command=generate,
              bg="#0e639c", fg="white", font=("Segoe UI", 9),
              relief="flat", padx=20, pady=8,
              cursor="hand2").pack(side="left", padx=5)

    tk.Button(btn_frame, text="Copy", command=copy_hw_key,
              bg="#5c2d91", fg="white", font=("Segoe UI", 9),
              relief="flat", padx=20, pady=8,
              cursor="hand2").pack(side="left", padx=5)

    hw_entry.bind("<Return>", lambda e: generate())

    # ============ FOOTER ============
    footer = tk.Frame(root, bg="#1e1e1e")
    footer.pack(fill="x", padx=20, pady=10)

    tk.Label(footer, text=f"Beta ends: {LicenseCore.BETA_END}",
             bg="#1e1e1e", fg="#858585",
             font=("Segoe UI", 9)).pack()

    tk.Label(footer, text="Feedback: Discord miui.1",
             bg="#1e1e1e", fg="#dcdcaa",
             font=("Segoe UI", 9)).pack()

    root.mainloop()
    return 0


if __name__ == "__main__":
    if "--cli" in sys.argv:
        sys.exit(cli_mode())
    else:
        sys.exit(gui_mode())
PYFILE

echo -e "  ${G}✅${D} generator.py updated (Beta)"
echo ""

# ============================================
# 4. UPDATE ACTIVATION DIALOG — BETA STYLE
# ============================================
echo -e "${B}[4/6]${D} Updating activation dialog for Beta..."

cat > src/gui_pro/license/activation_dialog.py << 'PYFILE'
"""
License Activation Dialog — Beta Edition
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QWidget, QMessageBox, QApplication
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QFont

try:
    from ..security.license_core import LicenseCore
except ImportError:
    LicenseCore = None


class LicenseActivation(QDialog):
    """Beta activation dialog"""

    activated = Signal(dict)

    def __init__(self, license_manager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("DXG — Beta Access")
        self.resize(720, 650)
        self.setStyleSheet("QDialog { background-color: #1e1e1e; }")

        self.license_manager = license_manager
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 25, 40, 25)
        layout.setSpacing(12)

        # ============ HEADER ============
        header = QLabel("DXG Beta")
        header.setFont(QFont("Consolas", 30, QFont.Bold))
        header.setStyleSheet("color: #4ec9b0;")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        sub = QLabel("Free Public Beta · Owner: miui · Discord: miui.1")
        sub.setFont(QFont("Segoe UI", 10))
        sub.setStyleSheet("color: #858585;")
        sub.setAlignment(Qt.AlignCenter)
        layout.addWidget(sub)

        # ============ BETA INFO ============
        beta_frame = QFrame()
        beta_frame.setStyleSheet("""
            QFrame {
                background-color: #1a2e2a;
                border: 2px solid #4ec9b0;
                border-radius: 8px;
                padding: 12px;
            }
        """)
        bl = QVBoxLayout(beta_frame)

        title = QLabel("FREE BETA ACCESS")
        title.setFont(QFont("Segoe UI", 11, QFont.Bold))
        title.setStyleSheet("color: #4ec9b0;")
        title.setAlignment(Qt.AlignCenter)
        bl.addWidget(title)

        if LicenseCore:
            days = LicenseCore.beta_days_left()
            beta_msg = QLabel(
                f"DXG is free during Beta · {days} days remaining\n"
                f"Beta ends: {LicenseCore.BETA_END}\n\n"
                f"Universal Beta Key: {LicenseCore.BETA_FREE_KEY}"
            )
        else:
            beta_msg = QLabel("Free beta access")

        beta_msg.setFont(QFont("Consolas", 10))
        beta_msg.setStyleSheet("color: #d4d4d4;")
        beta_msg.setAlignment(Qt.AlignCenter)
        bl.addWidget(beta_msg)

        layout.addWidget(beta_frame)

        # ============ QUICK ACTIVATE ============
        quick_btn = QPushButton("Use Free Beta Key (1-click)")
        quick_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e7a0e;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 12pt;
            }
            QPushButton:hover { background-color: #1a9a1a; }
        """)
        quick_btn.clicked.connect(self._use_free_key)
        layout.addWidget(quick_btn)

        # ============ SEPARATOR ============
        sep_frame = QFrame()
        sep_frame.setFrameShape(QFrame.HLine)
        sep_frame.setStyleSheet("background-color: #3e3e42; max-height: 1px;")
        layout.addWidget(sep_frame)

        # ============ HARDWARE ID ============
        hw_title = QLabel("Or use Hardware-Bound Key:")
        hw_title.setFont(QFont("Segoe UI", 10))
        hw_title.setStyleSheet("color: #dcdcaa;")
        layout.addWidget(hw_title)

        hw_frame = QFrame()
        hw_frame.setStyleSheet("""
            QFrame {
                background-color: #2d2d30;
                border: 1px solid #3e3e42;
                border-radius: 5px;
                padding: 8px;
            }
        """)
        hwl = QVBoxLayout(hw_frame)

        hw_id = self.license_manager.get_hardware_id()
        hw_row = QHBoxLayout()

        hw_val = QLabel(hw_id.upper())
        hw_val.setFont(QFont("Consolas", 12, QFont.Bold))
        hw_val.setStyleSheet("color: #4ec9b0; letter-spacing: 1px;")
        hw_val.setTextInteractionFlags(Qt.TextSelectableByMouse)
        hw_row.addWidget(hw_val)

        hw_row.addStretch()

        copy_btn = QPushButton("Copy")
        copy_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c;
                color: white;
                border: none;
                padding: 5px 12px;
                border-radius: 3px;
                font-size: 9pt;
            }
            QPushButton:hover { background-color: #1177bb; }
        """)
        copy_btn.clicked.connect(lambda: self._copy_hwid(hw_id))
        hw_row.addWidget(copy_btn)

        hwl.addLayout(hw_row)

        hw_info = QLabel("Generate a key with LicenseGenerator.exe")
        hw_info.setFont(QFont("Segoe UI", 8))
        hw_info.setStyleSheet("color: #858585;")
        hwl.addWidget(hw_info)

        layout.addWidget(hw_frame)

        # ============ KEY INPUT ============
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("DXG-BETA-XXXX-XXXX-XXXX")
        self.key_input.setFont(QFont("Consolas", 11))
        self.key_input.setAlignment(Qt.AlignCenter)
        self.key_input.setStyleSheet("""
            QLineEdit {
                background-color: #252526;
                color: #ffffff;
                border: 2px solid #3e3e42;
                border-radius: 4px;
                padding: 10px;
                font-size: 11pt;
                letter-spacing: 1px;
            }
            QLineEdit:focus {
                border: 2px solid #4ec9b0;
            }
        """)
        self.key_input.returnPressed.connect(self._try_activate)
        layout.addWidget(self.key_input)

        # ============ STATUS ============
        self.status = QLabel("")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setStyleSheet("color: #f44747;")
        layout.addWidget(self.status)

        # ============ ACTIVATE ============
        activate_btn = QPushButton("ACTIVATE")
        activate_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c;
                color: white;
                border: none;
                padding: 10px;
                border-radius: 4px;
                font-weight: bold;
                font-size: 11pt;
            }
            QPushButton:hover { background-color: #1177bb; }
        """)
        activate_btn.clicked.connect(self._try_activate)
        layout.addWidget(activate_btn)

        layout.addStretch()

        # ============ BOTTOM ============
        bottom = QHBoxLayout()

        info_btn = QPushButton("About Beta")
        info_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #dcdcaa;
                border: 1px solid #3e3e42;
                padding: 6px 15px;
                border-radius: 3px;
            }
            QPushButton:hover { background-color: #3e3e42; }
        """)
        info_btn.clicked.connect(self._show_info)
        bottom.addWidget(info_btn)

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

    def _copy_hwid(self, hw_id):
        QApplication.clipboard().setText(hw_id.upper())
        self.status.setStyleSheet("color: #4ec9b0;")
        self.status.setText("Hardware ID copied")

    def _use_free_key(self):
        """Quick activate with free key"""
        if not LicenseCore:
            self.status.setText("License core not available")
            return
        self.key_input.setText(LicenseCore.BETA_FREE_KEY)
        self._try_activate()

    def _try_activate(self):
        key = self.key_input.text().strip().upper()
        if not key:
            self.status.setStyleSheet("color: #f44747;")
            self.status.setText("Enter a key")
            return

        result = self.license_manager.activate(key)

        if result["success"]:
            self.status.setStyleSheet("color: #4ec9b0;")
            self.status.setText("Activated! Welcome to DXG Beta")
            self.activated.emit(result["license"])
            from PySide6.QtCore import QTimer
            QTimer.singleShot(700, self.accept)
        else:
            self.status.setStyleSheet("color: #f44747;")
            self.status.setText(result.get("error", "Failed"))

    def _show_info(self):
        QMessageBox.information(
            self,
            "About DXG Beta",
            "DXG Beta Edition\n\n"
            "This software is FREE during beta.\n"
            "Beta ends: 2026-12-31\n\n"
            "Two ways to activate:\n\n"
            "1. Free Beta Key (universal):\n"
            "   DXG-BETA-2026-FREE-OPEN\n\n"
            "2. Hardware-Bound Key:\n"
            "   • Run LicenseGenerator.exe\n"
            "   • Enter your Hardware ID\n"
            "   • Get your personal key\n\n"
            "Feedback:\n"
            "  Discord: miui.1\n\n"
            "The source code may be released\n"
            "publicly if the project succeeds."
        )
PYFILE

echo -e "  ${G}✅${D} activation dialog updated"
echo ""

# ============================================
# 5. CREATE BETA README
# ============================================
echo -e "${B}[5/6]${D} Creating Beta README..."

cat > BETA_README.txt << 'TXT'
═══════════════════════════════════════════════════════════
  DXG Beta Edition — Free Public Beta
═══════════════════════════════════════════════════════════

Developer:  miui
Discord:    miui.1
Version:    31.0 Beta
Beta ends:  2026-12-31

───────────────────────────────────────────────────────────
  WHAT IS THIS?
───────────────────────────────────────────────────────────

DXG is a reverse engineering suite for offline games.
It combines:
  • IDA Pro 9.4 API compatibility
  • Ghidra + RetDec decompilers
  • Frida dynamic instrumentation
  • Source reconstruction engine
  • Quantum Learning Graph

This is a FREE BETA. No payment required.

───────────────────────────────────────────────────────────
  HOW TO ACTIVATE
───────────────────────────────────────────────────────────

OPTION 1: Universal Free Beta Key
─────────────────────────────────
Just use this key:
    DXG-BETA-2026-FREE-OPEN

Works on any machine during beta.


OPTION 2: Hardware-Bound Key
─────────────────────────────
1. Run DXG.exe
2. Copy your Hardware ID
3. Run LicenseGenerator.exe
4. Paste Hardware ID
5. Get your personal key
6. Enter it in DXG

Why? So we can track how many
unique users are testing DXG.

───────────────────────────────────────────────────────────
  BETA TERMS
───────────────────────────────────────────────────────────

✓ Free to use during beta
✓ No payment
✓ No account required
✓ Works offline
✓ No telemetry

⚠ Beta may expire: 2026-12-31
⚠ Back up your data
⚠ Some features may change

───────────────────────────────────────────────────────────
  FEEDBACK
───────────────────────────────────────────────────────────

Bug reports, ideas, feedback:
  Discord: miui.1

If the project succeeds, the source
code may be released publicly.

───────────────────────────────────────────────────────────
  WHAT'S INCLUDED
───────────────────────────────────────────────────────────

• Full IDA Pro 9.4 API
• All decompilers (Ghidra, RetDec)
• Frida integration
• Panel docking
• Layout save/restore
• Python console
• Function graphs
• XRefs graphs
• Call graphs
• ROData maps
• Strings analysis
• Symbol extraction
• Source reconstruction
• Quantum Learning Graph
• And much more...

───────────────────────────────────────────────────────────
  Copyright © 2026 — miui (Discord: miui.1)
  All rights reserved
───────────────────────────────────────────────────────────
TXT

echo -e "  ${G}✅${D} BETA_README.txt"
echo ""

# ============================================
# 6. SYNC + TEST
# ============================================
echo -e "${B}[6/6]${D} Syncing and testing..."

mkdir -p FIXES2/DXG/license_gen
mkdir -p FIXES2/DXG/src/gui_pro/security

cp -r src/gui_pro/* FIXES2/DXG/src/gui_pro/ 2>/dev/null
cp -r license_gen/* FIXES2/DXG/license_gen/ 2>/dev/null
cp BETA_README.txt FIXES2/DXG/ 2>/dev/null
cp build_license_gen.bat FIXES2/DXG/ 2>/dev/null

# Test
echo ""
echo -e "  ${B}Testing Beta License Core:${D}"
python3 -c "
import sys
sys.path.insert(0, 'src')
from gui_pro.security.license_core import LicenseCore

info = LicenseCore.get_beta_info()
print(f'  Version:     {info[\"version\"]}')
print(f'  Beta end:    {info[\"end\"]}')
print(f'  Days left:   {info[\"days_left\"]}')
print(f'  Free key:    {info[\"free_key\"]}')
print()

# Test hardware key
hw = 'A1B2C3D4E5F60708'
key = LicenseCore.generate_key(hw, 'user')
print(f'  HW key test: {key}')
result = LicenseCore.verify_key(key, hw)
print(f'  Verify:      {result}')
"

echo ""
echo -e "  ${B}Syntax check:${D}"
python3 -c "
import py_compile
from pathlib import Path
files = list(Path('src/gui_pro').rglob('*.py')) + list(Path('license_gen').rglob('*.py'))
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
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo -e "${B}  ✅ DXG v31 BETA COMPLETE${D}"
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""
echo -e "  ${B}Beta System:${D}"
echo -e "    • Universal Free Key: DXG-BETA-2026-FREE-OPEN"
echo -e "    • Hardware-bound keys via LicenseGenerator"
echo -e "    • Auto-expires: 2026-12-31"
echo -e "    • No payment required"
echo ""
echo -e "  ${B}Distribution:${D}"
echo -e "    Give users:"
echo -e "      1. DXG.exe (or DXG_Portable folder)"
echo -e "      2. LicenseGenerator.exe"
echo -e "      3. BETA_README.txt"
echo ""
echo -e "  ${B}Users can activate with:${D}"
echo -e "    Option 1: DXG-BETA-2026-FREE-OPEN (anywhere)"
echo -e "    Option 2: Personal HW key"
echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""
