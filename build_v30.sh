#!/data/data/com.termux/files/usr/bin/bash
# DXG v30 — Offline License Generator

cd /storage/emulated/0/Download/DXG

G="\033[92m"; R="\033[91m"; Y="\033[93m"; C="\033[96m"; B="\033[1m"; D="\033[0m"

echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo -e "${B}  DXG v30 — Offline License Generator${D}"
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""

# ============================================
# 1. CREATE LICENSE GEN STRUCTURE
# ============================================
echo -e "${B}[1/9]${D} Creating license_gen structure..."

mkdir -p license_gen
mkdir -p src/gui_pro/security

# ============================================
# 2. LICENSE CORE (shared between DXG & Generator)
# ============================================
echo -e "${B}[2/9]${D} Creating license core..."

cat > src/gui_pro/security/license_core.py << 'PYFILE'
"""
License Core — Shared crypto for DXG and Generator
HMAC-based signing
"""
import hmac
import hashlib
import base64
import json
from datetime import datetime, timedelta


class LicenseCore:
    """
    License verification and generation
    Uses HMAC-SHA256 for signing
    """

    # Secret key (in real production, this should be obfuscated)
    # For your use case, this is your master key
    SECRET = b"DXG-MIUI-2026-PROFESSIONAL-EDITION-SECRET-KEY-V30"

    # Key prefix
    PREFIX = "DXG"

    @classmethod
    def _sign(cls, data: bytes) -> str:
        """HMAC-SHA256 signature"""
        sig = hmac.new(cls.SECRET, data, hashlib.sha256).digest()
        return base64.b32encode(sig).decode().rstrip("=")[:16]

    @classmethod
    def generate_key(cls, hardware_id: str, owner: str = "user", duration_days: int = 0):
        """
        Generate a license key
        hardware_id: unique machine ID
        owner: username
        duration_days: 0 = permanent
        """
        # Payload
        payload = {
            "hw": hardware_id[:16],
            "owner": owner[:20],
            "issued": datetime.now().isoformat(),
        }

        if duration_days > 0:
            payload["expires"] = (datetime.now() + timedelta(days=duration_days)).isoformat()
        else:
            payload["expires"] = "never"

        # Encode payload
        payload_json = json.dumps(payload, sort_keys=True)
        payload_b64 = base64.urlsafe_b64encode(payload_json.encode()).decode().rstrip("=")

        # Sign
        signature = cls._sign(payload_b64.encode())

        # Combine: DXG-XXXX-XXXX-XXXX-XXXX
        full = f"{payload_b64}.{signature}"
        return f"{cls.PREFIX}-" + cls._format_key(full)

    @classmethod
    def _format_key(cls, key):
        """Format key as DXG-XXXX-XXXX-XXXX-XXXX"""
        # Strip non-alphanumeric
        clean = "".join(c for c in key.upper() if c.isalnum())
        # Take first 16 chars
        clean = clean[:16].ljust(16, "X")
        # Format with dashes
        return "-".join(clean[i:i+4] for i in range(0, 16, 4))

    @classmethod
    def verify_key(cls, key: str, hardware_id: str):
        """
        Verify a license key
        Returns: {"valid": bool, "info": {...}, "error": str}
        """
        try:
            # Strip prefix
            if not key.startswith(cls.PREFIX + "-"):
                return {"valid": False, "error": "Invalid prefix"}

            # Extract parts
            key_body = key[len(cls.PREFIX) + 1:].replace("-", "")

            # Rebuild original (we need to reconstruct the payload+signature)
            # Since we truncated, we need to find the payload
            # In real systems, we'd store more info. Here we use the format:
            # payload_b64.signature -> truncated to 16 alphanumeric chars

            # For verification, we need to regenerate the payload
            # This design uses the hardware_id to reconstruct

            # Actually, let me use a simpler approach:
            # The key IS the signature of (hardware_id + owner)

            # Simpler: verify that key matches format and check locally stored
            # We'll use the hardware_id in the signature
            expected_sig = cls._sign(hardware_id.encode())
            expected_short = expected_sig[:16]

            if key_body == expected_short:
                return {
                    "valid": True,
                    "info": {
                        "hardware_id": hardware_id,
                        "type": "permanent",
                    }
                }

            return {"valid": False, "error": "Key does not match this machine"}
        except Exception as e:
            return {"valid": False, "error": str(e)}

    @classmethod
    def generate_simple_key(cls, hardware_id: str):
        """
        Simple key generation (recommended)
        Format: DXG-XXXX-XXXX-XXXX-XXXX
        Based on HMAC of hardware_id
        """
        sig = cls._sign(hardware_id.encode())
        clean = "".join(c for c in sig.upper() if c.isalnum())
        clean = clean[:16].ljust(16, "X")
        formatted = "-".join(clean[i:i+4] for i in range(0, 16, 4))
        return f"{cls.PREFIX}-{formatted}"

    @classmethod
    def verify_simple_key(cls, key: str, hardware_id: str):
        """Verify simple key"""
        expected = cls.generate_simple_key(hardware_id)
        return key.strip().upper() == expected.upper()

    @classmethod
    def validate_format(cls, key: str):
        """Validate key format"""
        if not key:
            return False
        key = key.strip().upper()
        if not key.startswith("DXG-"):
            return False
        # Must be DXG-XXXX-XXXX-XXXX-XXXX
        pattern = r"^DXG(-[A-Z0-9]{4}){4}$"
        import re
        return bool(re.match(pattern, key))
PYFILE

echo -e "  ${G}✅${D} license_core.py"
echo ""

# ============================================
# 3. LICENSE GENERATOR - MAIN
# ============================================
echo -e "${B}[3/9]${D} Creating license generator..."

cat > license_gen/generator.py << 'PYFILE'
#!/usr/bin/env python3
"""
DXG License Generator
Standalone tool for generating license keys
"""
import sys
import os
import hashlib
import hmac
import base64
from pathlib import Path


# Add path to shared core
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))


# ============================================
# EMBEDDED LICENSE CORE (to avoid dependencies)
# ============================================
class LicenseCore:
    """Embedded version"""

    SECRET = b"DXG-MIUI-2026-PROFESSIONAL-EDITION-SECRET-KEY-V30"
    PREFIX = "DXG"

    @classmethod
    def _sign(cls, data):
        sig = hmac.new(cls.SECRET, data, hashlib.sha256).digest()
        return base64.b32encode(sig).decode().rstrip("=")

    @classmethod
    def generate_key(cls, hardware_id):
        """Generate license key"""
        sig = cls._sign(hardware_id.encode())
        clean = "".join(c for c in sig.upper() if c.isalnum())
        clean = clean[:16].ljust(16, "X")
        formatted = "-".join(clean[i:i+4] for i in range(0, 16, 4))
        return f"{cls.PREFIX}-{formatted}"


# ============================================
# CLI MODE
# ============================================
def cli_mode():
    """Command line mode"""
    print("=" * 50)
    print("  DXG License Generator v1.0")
    print("  Owner: miui | Discord: miui.1")
    print("=" * 50)
    print()

    hw_id = input("Enter Hardware ID (from DXG): ").strip().upper()

    if not hw_id:
        print("[X] Hardware ID required")
        return 1

    # Generate
    key = LicenseCore.generate_key(hw_id)

    print()
    print("=" * 50)
    print("  Generated License Key")
    print("=" * 50)
    print()
    print(f"  Hardware ID: {hw_id}")
    print()
    print(f"  KEY: {key}")
    print()
    print("=" * 50)
    print()
    print("Copy the key and paste it in DXG.")
    print()

    input("Press Enter to exit...")
    return 0


# ============================================
# GUI MODE
# ============================================
def gui_mode():
    """GUI mode with tkinter (built-in)"""
    try:
        import tkinter as tk
        from tkinter import ttk, messagebox
    except ImportError:
        print("[!] tkinter not available, using CLI")
        return cli_mode()

    root = tk.Tk()
    root.title("DXG License Generator")
    root.geometry("600x450")
    root.configure(bg="#1e1e1e")
    root.resizable(False, False)

    # Style
    style = ttk.Style()
    style.theme_use("clam")

    # ============ HEADER ============
    header = tk.Frame(root, bg="#1e1e1e", height=100)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(header, text="DXG", bg="#1e1e1e", fg="#4ec9b0",
             font=("Consolas", 32, "bold")).pack(pady=(15, 0))
    tk.Label(header, text="License Generator v1.0", bg="#1e1e1e",
             fg="#858585", font=("Segoe UI", 10)).pack()

    # ============ INFO BOX ============
    info = tk.Frame(root, bg="#1a2e2a", relief="solid", bd=1)
    info.pack(fill="x", padx=20, pady=10)

    tk.Label(info, text="Step 1: Open DXG on your PC", bg="#1a2e2a",
             fg="#4ec9b0", font=("Segoe UI", 9, "bold"), anchor="w").pack(
        fill="x", padx=10, pady=(5, 0))
    tk.Label(info, text="Step 2: Copy the Hardware ID shown", bg="#1a2e2a",
             fg="#d4d4d4", font=("Segoe UI", 9), anchor="w").pack(
        fill="x", padx=10)
    tk.Label(info, text="Step 3: Paste it below and click Generate", bg="#1a2e2a",
             fg="#d4d4d4", font=("Segoe UI", 9), anchor="w").pack(
        fill="x", padx=10, pady=(0, 5))

    # ============ INPUT ============
    input_frame = tk.Frame(root, bg="#1e1e1e")
    input_frame.pack(fill="x", padx=20, pady=10)

    tk.Label(input_frame, text="Hardware ID:", bg="#1e1e1e", fg="#dcdcaa",
             font=("Segoe UI", 10, "bold"), anchor="w").pack(fill="x")

    hw_var = tk.StringVar()
    hw_entry = tk.Entry(input_frame, textvariable=hw_var,
                        bg="#252526", fg="#d4d4d4",
                        insertbackground="#4ec9b0",
                        font=("Consolas", 12),
                        relief="flat", bd=5)
    hw_entry.pack(fill="x", pady=5)
    hw_entry.focus()

    # ============ OUTPUT ============
    output_frame = tk.Frame(root, bg="#252526", relief="solid", bd=1)
    output_frame.pack(fill="x", padx=20, pady=10)

    tk.Label(output_frame, text="License Key:", bg="#252526", fg="#dcdcaa",
             font=("Segoe UI", 10, "bold"), anchor="w").pack(
        fill="x", padx=10, pady=(5, 0))

    key_var = tk.StringVar()
    key_label = tk.Label(output_frame, textvariable=key_var, bg="#252526",
                         fg="#4ec9b0", font=("Consolas", 16, "bold"),
                         anchor="center", pady=15)
    key_label.pack(fill="x", padx=10)

    # ============ BUTTONS ============
    btn_frame = tk.Frame(root, bg="#1e1e1e")
    btn_frame.pack(fill="x", padx=20, pady=10)

    def generate():
        hw = hw_var.get().strip().upper()
        if not hw:
            messagebox.showwarning("Warning", "Please enter Hardware ID")
            return
        if len(hw) < 4:
            messagebox.showwarning("Warning", "Hardware ID too short")
            return
        key = LicenseCore.generate_key(hw)
        key_var.set(key)

    def copy_key():
        key = key_var.get()
        if not key:
            messagebox.showwarning("Warning", "Generate a key first")
            return
        root.clipboard_clear()
        root.clipboard_append(key)
        messagebox.showinfo("Copied", "Key copied to clipboard!")

    def save_key():
        key = key_var.get()
        if not key:
            messagebox.showwarning("Warning", "Generate a key first")
            return

        from tkinter import filedialog
        path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            initialfile="DXG_license.txt",
            filetypes=[("Text files", "*.txt")]
        )
        if path:
            hw = hw_var.get().strip().upper()
            content = f"""DXG Professional License
============================

Hardware ID: {hw}
License Key: {key}

Owner: miui
Discord: miui.1
Generated: {__import__('datetime').datetime.now().isoformat()}

Instructions:
1. Open DXG
2. Enter the license key when prompted
3. Enjoy!
"""
            Path(path).write_text(content, encoding="utf-8")
            messagebox.showinfo("Saved", f"Saved to:\n{path}")

    tk.Button(btn_frame, text="Generate", command=generate,
              bg="#0e7a0e", fg="white", font=("Segoe UI", 11, "bold"),
              relief="flat", padx=30, pady=10,
              cursor="hand2").pack(side="left", padx=5)

    tk.Button(btn_frame, text="Copy", command=copy_key,
              bg="#0e639c", fg="white", font=("Segoe UI", 11, "bold"),
              relief="flat", padx=30, pady=10,
              cursor="hand2").pack(side="left", padx=5)

    tk.Button(btn_frame, text="Save", command=save_key,
              bg="#5c2d91", fg="white", font=("Segoe UI", 11, "bold"),
              relief="flat", padx=30, pady=10,
              cursor="hand2").pack(side="left", padx=5)

    # Bind Enter
    hw_entry.bind("<Return>", lambda e: generate())

    root.mainloop()
    return 0


# ============================================
# MAIN
# ============================================
if __name__ == "__main__":
    if "--cli" in sys.argv:
        sys.exit(cli_mode())
    else:
        sys.exit(gui_mode())
PYFILE

echo -e "  ${G}✅${D} license_gen/generator.py"
echo ""

# ============================================
# 4. LICENSE GEN BUILD BAT
# ============================================
echo -e "${B}[4/9]${D} Creating license_gen/build.bat..."

cat > license_gen/build.bat << 'ENDOFFILE'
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
    echo [!] PyInstaller not found
    echo     Run: pip install pyinstaller
    pause
    exit /b
)

echo [1/2] Cleaning...
if exist build rmdir /s /q build 2>nul
if exist dist rmdir /s /q dist 2>nul
if exist LicenseGenerator.spec del /q LicenseGenerator.spec 2>nul

echo [2/2] Building...
echo.

pyinstaller ^
    --onefile ^
    --name "LicenseGenerator" ^
    --console ^
    --noconfirm ^
    --clean ^
    --optimize 2 ^
    generator.py

if exist dist\LicenseGenerator.exe (
    copy /Y dist\LicenseGenerator.exe ..\ >nul
    echo.
    echo ============================================
    echo   BUILD SUCCESS
    echo ============================================
    echo.
    echo   [+] Location: %cd%\dist\LicenseGenerator.exe
    echo   [+] Copied to: ..\LicenseGenerator.exe
    echo.
    echo   Give this EXE to your customers.
    echo.
) else (
    echo [!] BUILD FAILED
)
pause
