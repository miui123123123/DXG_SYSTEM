#!/usr/bin/env python3
"""
DXG v32 PRO — Launcher
Welcome → License → Thank You → Main Window
"""
import sys
import os
import traceback
from pathlib import Path


# ============================================
# FIND ROOT
# ============================================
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
    print("  GameReaper DXG v32 — PRO Edition")
    print("  Owner: miui  |  Discord: miui.1")
    print("=" * 60)
    print()

    # ============================================
    # CHECK PYSIDE6
    # ============================================
    try:
        from PySide6.QtWidgets import QApplication, QDialog
        from PySide6.QtCore import QTimer
    except ImportError as e:
        print(f"[!] PySide6 not installed: {e}")
        print("    Run: install_pyside.bat")
        input("Press Enter...")
        return 1

    # ============================================
    # INSTALL ERROR HANDLER
    # ============================================
    try:
        from gui_pro.error_handler import install_global_handler
        install_global_handler()
        print("[+] Error handler installed")
    except Exception as e:
        print(f"[!] Error handler: {e}")

    # ============================================
    # LOAD DXG
    # ============================================
    print("[*] Loading DXG...")
    try:
        from dxg_loader import load_dxg
        DXG, loaded, failed = load_dxg()
        print(f"[+] Extensions: {len(loaded)}/12")
        if failed:
            print(f"[!] Failed: {failed}")
    except Exception as e:
        print(f"[!] DXG load failed: {e}")
        traceback.print_exc()
        input("Press Enter...")
        return 1

    dxg = DXG()
    cmds = [m for m in dir(dxg) if m.startswith("cmd_")]
    print(f"[+] Commands: {len(cmds)}")
    print()

    # ============================================
    # CREATE QAPP
    # ============================================
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("GameReaper DXG")
    app.setApplicationVersion("32.0")

    # ============================================
    # STEP 1: LICENSE CHECK
    # ============================================
    print("[*] Checking license...")
    from gui_pro.license.manager import LicenseManager
    from gui_pro.license.activation_dialog import LicenseActivation

    license_mgr = LicenseManager(APP_DATA)
    print()

    # ============================================
    # STEP 3: WELCOME WIZARD
    # ============================================
    print("[*] Opening Welcome Wizard...")
    try:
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
        print(f"[+] Workflow: {workflow}")

    except Exception as e:
        print(f"[!] Welcome Wizard: {e}")
        traceback.print_exc()
        workflow = None
        data = {}

    # ============================================
    # STEP 4: MAIN WINDOW
    # ============================================
    print("[*] Opening main window...")

    try:
        from gui_pro.main_window import DXGMainWindow

        window = DXGMainWindow(dxg)
        window.show()

        # Show license info in log
        window.log("=" * 50)
        window.log("  DXG PRO Edition")
        window.log("  Licensed to: miui")
        window.log("  Discord: miui.1")
        window.log("=" * 50)
        window.log("")

        # ============================================
        # STEP 5: START WORKFLOW
        # ============================================
        if workflow:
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

    except Exception as e:
        print(f"[!] GUI error: {e}")
        traceback.print_exc()
        input("Press Enter...")
        return 1


if __name__ == "__main__":
    sys.exit(main())
