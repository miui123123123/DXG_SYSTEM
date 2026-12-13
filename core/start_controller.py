"""
Start Controller - Prepares everything, waits for START button,
then launches the game and attaches all analyzers
"""
import time
import threading
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from core.game_manager import GameManager


class StartController:
    """Prepares game, waits for START, then launches everything"""

    def __init__(self, console=None):
        self.console = console
        self.gm = GameManager()
        self.current_exe = None
        self.current_pid = None
        self.launcher = None
        self.scanner = None
        self.frida = None
        self.recorder = None
        self.ready = False
        self.running = False

    def prepare(self, exe_path, name=None):
        """Prepare a game - create folder, analyze, save config (NOT launch)"""
        exe_path = Path(exe_path).resolve()
        if not exe_path.exists():
            return {"error": f"File not found: {exe_path}"}

        self.current_exe = exe_path
        folder = self.gm.get_game_folder(exe_path)

        config = {
            "game_name": name or exe_path.stem,
            "exe_path": str(exe_path),
            "prepared_at": time.time(),
            "status": "ready",
        }
        self.gm.save_config(exe_path, config)

        self.ready = True

        return {
            "status": "prepared",
            "folder": str(folder),
            "exe": str(exe_path),
            "config": config,
        }

    def get_game_folder(self):
        if not self.current_exe:
            return None
        return self.gm.get_game_folder(self.current_exe)

    def start(self, on_message=None):
        """START the game and attach everything"""
        if not self.ready or not self.current_exe:
            return {"error": "No game prepared"}

        cb = on_message or (lambda m: print(m))
        cb(f"[START] Launching: {self.current_exe}")

        # Import here to avoid circular
        from core.launcher import GameLauncher
        from core.scanner import MemoryScanner
        from core.frida_engine import FridaEngine
        from core.live_recorder import LiveRecorder

        # 1. Launch
        self.launcher = GameLauncher(callback=cb)
        try:
            pid = self.launcher.launch(str(self.current_exe))
            self.current_pid = pid
            cb(f"[START] Launched PID: {pid}")
        except Exception as e:
            return {"error": f"Launch failed: {e}"}

        # 2. Attach scanner
        try:
            self.scanner = MemoryScanner(pid)
            self.scanner.open()
            cb("[START] Memory attached")
        except Exception as e:
            cb(f"[START] Scanner failed: {e}")
            return {"error": str(e)}

        # 3. Frida
        try:
            self.frida = FridaEngine(on_message=on_message)
            self.frida.attach(pid)
            cb("[START] Frida attached")
        except Exception as e:
            cb(f"[START] Frida: {e}")

        # 4. Live recorder
        self.recorder = LiveRecorder(scanner=self.scanner, frida_engine=self.frida, interval=5)
        self.recorder.start()
        cb("[START] Live recording ON")

        # 5. Mark run
        self.gm.mark_run(self.current_exe)

        self.running = True
        return {
            "status": "running",
            "pid": pid,
            "folder": str(self.get_game_folder()),
        }

    def stop(self):
        if self.recorder:
            self.recorder.stop()
        if self.frida:
            try:
                self.frida.detach()
            except Exception:
                pass
        if self.launcher:
            self.launcher.kill()
        self.running = False

    def is_running(self):
        if self.launcher:
            return self.launcher.is_running()
        return False
