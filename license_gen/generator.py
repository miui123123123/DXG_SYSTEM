#!/usr/bin/env python3
"""DXG License Generator — PRO Edition"""
import sys
import hashlib
import hmac
import base64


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
    print("Universal Keys (any work):")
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

    header = tk.Frame(root, bg="#1e1e1e", height=120)
    header.pack(fill="x")
    header.pack_propagate(False)

    tk.Label(header, text="DXG", bg="#1e1e1e", fg="#4ec9b0",
             font=("Consolas", 36, "bold")).pack(pady=(15, 0))
    tk.Label(header, text="License Generator — PRO Edition", bg="#1e1e1e",
             fg="#858585", font=("Segoe UI", 11)).pack()
    tk.Label(header, text="Owner: miui  ·  Discord: miui.1", bg="#1e1e1e",
             fg="#dcdcaa", font=("Segoe UI", 9)).pack()

    uni = tk.Frame(root, bg="#1a2e2a", relief="solid", bd=2)
    uni.pack(fill="x", padx=20, pady=10)

    tk.Label(uni, text="UNIVERSAL KEYS (any work)", bg="#1a2e2a",
             fg="#4ec9b0", font=("Segoe UI", 10, "bold")).pack(pady=(10, 5))
    tk.Label(uni, text="1    2    3    4", bg="#1a2e2a",
             fg="#ffffff", font=("Consolas", 18, "bold")).pack(pady=5)
    tk.Label(uni, text="PRO Master Key:", bg="#1a2e2a",
             fg="#858585", font=("Segoe UI", 8)).pack(pady=(10, 0))

    master_key = LicenseCore.PRO_KEY
    tk.Label(uni, text=master_key, bg="#1a2e2a",
             fg="#dcdcaa", font=("Consolas", 12, "bold")).pack(pady=(0, 5))

    def copy_master():
        root.clipboard_clear()
        root.clipboard_append(master_key)
        messagebox.showinfo("Copied", "Master key copied!")

    tk.Button(uni, text="Copy Master Key", command=copy_master,
              bg="#0e7a0e", fg="white", font=("Segoe UI", 9),
              relief="flat", padx=15, pady=5).pack(pady=(0, 10))

    hw = tk.Frame(root, bg="#252526", relief="solid", bd=1)
    hw.pack(fill="x", padx=20, pady=10)

    tk.Label(hw, text="Personal Hardware Key", bg="#252526",
             fg="#dcdcaa", font=("Segoe UI", 10, "bold")).pack(pady=(10, 3))
    tk.Label(hw, text="Hardware ID:", bg="#252526",
             fg="#d4d4d4", font=("Segoe UI", 9), anchor="w").pack(
        fill="x", padx=15, pady=(10, 0))

    hw_var = tk.StringVar()
    hw_entry = tk.Entry(hw, textvariable=hw_var, bg="#1e1e1e", fg="#d4d4d4",
                        insertbackground="#4ec9b0",
                        font=("Consolas", 11), relief="flat", bd=5)
    hw_entry.pack(fill="x", padx=15, pady=5)

    key_var = tk.StringVar(value="—")
    tk.Label(hw, textvariable=key_var, bg="#1a2e2a", fg="#4ec9b0",
             font=("Consolas", 13, "bold"), pady=10).pack(fill="x", padx=15, pady=5)

    bf = tk.Frame(hw, bg="#252526")
    bf.pack(fill="x", padx=15, pady=(0, 10))

    def gen():
        h = hw_var.get().strip().upper()
        if not h:
            messagebox.showwarning("Warning", "Enter Hardware ID")
            return
        key_var.set(LicenseCore.generate_key(h, "miui"))

    def copy_hw():
        k = key_var.get()
        if k == "—":
            return
        root.clipboard_clear()
        root.clipboard_append(k)
        messagebox.showinfo("Copied", "Key copied!")

    tk.Button(bf, text="Generate", command=gen, bg="#0e639c", fg="white",
              font=("Segoe UI", 9), relief="flat", padx=20, pady=8).pack(
        side="left", padx=5)
    tk.Button(bf, text="Copy", command=copy_hw, bg="#5c2d91", fg="white",
              font=("Segoe UI", 9), relief="flat", padx=20, pady=8).pack(
        side="left", padx=5)

    hw_entry.bind("<Return>", lambda e: gen())

    footer = tk.Frame(root, bg="#1e1e1e")
    footer.pack(fill="x", padx=20, pady=10)
    tk.Label(footer, text="DXG PRO — Full access forever", bg="#1e1e1e",
             fg="#4ec9b0", font=("Segoe UI", 9, "bold")).pack()
    tk.Label(footer, text="© 2026 — miui (Discord: miui.1)", bg="#1e1e1e",
             fg="#858585", font=("Segoe UI", 8)).pack()

    root.mainloop()
    return 0


if __name__ == "__main__":
    if "--cli" in sys.argv:
        sys.exit(cli_mode())
    else:
        sys.exit(gui_mode())
