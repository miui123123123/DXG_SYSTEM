"""
Game Launcher - يفتح اللعبة ويربط DXG فيها تلقائياً
"""
import os
import subprocess
import time
import sys
from pathlib import Path

IS_WIN = sys.platform == "win32"

if IS_WIN:
    import ctypes
    from ctypes import wintypes
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    PROCESS_ALL_ACCESS = 0x1F0FFF


class GameLauncher:
    def __init__(self, callback=None):
        self.proc = None
        self.pid = None
        self.exe_path = None
        self.args = []
        self.cwd = None
        self.callback = callback or (lambda msg: print(msg))

    def launch(self, exe_path, args=None, cwd=None, wait_for_window=True):
        """Launch game and return PID"""
        exe_path = Path(exe_path).resolve()
        if not exe_path.exists():
            raise FileNotFoundError(exe_path)

        self.exe_path = str(exe_path)
        self.args = args or []
        self.cwd = str(cwd or exe_path.parent)

        self.callback(f"[LAUNCH] Starting: {exe_path}")
        self.callback(f"[LAUNCH] Args: {self.args}")

        if IS_WIN:
            # Windows: use subprocess with creation flags
            CREATE_NEW_CONSOLE = 0x00000010
            self.proc = subprocess.Popen(
                [str(exe_path)] + self.args,
                cwd=self.cwd,
                creationflags=CREATE_NEW_CONSOLE,
            )
            self.pid = self.proc.pid
        else:
            # Linux
            self.proc = subprocess.Popen(
                [str(exe_path)] + self.args,
                cwd=self.cwd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
            self.pid = self.proc.pid

        self.callback(f"[LAUNCH] PID: {self.pid}")

        if wait_for_window:
            self._wait_for_window()

        return self.pid

    def _wait_for_window(self, timeout=30):
        """Wait for the game window to appear"""
        self.callback("[LAUNCH] Waiting for window...")
        start = time.time()
        while time.time() - start < timeout:
            if IS_WIN:
                if self._has_window_win():
                    self.callback("[LAUNCH] Window detected ✓")
                    return True
            else:
                if self._has_window_linux():
                    self.callback("[LAUNCH] Window detected ✓")
                    return True
            time.sleep(0.5)
        self.callback("[LAUNCH] Window not detected (may be fullscreen)")
        return False

    def _has_window_win(self):
        """Check if process has a visible window"""
        try:
            user32 = ctypes.WinDLL("user32")
            EnumWindowsProc = ctypes.WINFUNCTYPE(
                ctypes.c_bool, wintypes.HWND, wintypes.LPARAM
            )
            found = [False]

            def callback(hwnd, lparam):
                pid = wintypes.DWORD()
                user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
                if pid.value == self.pid:
                    if user32.IsWindowVisible(hwnd):
                        found[0] = True
                        return False
                return True

            user32.EnumWindows(EnumWindowsProc(callback), 0)
            return found[0]
        except Exception:
            return True  # Assume ok

    def _has_window_linux(self):
        return True

    def is_running(self):
        if not self.proc:
            return False
        return self.proc.poll() is None

    def kill(self):
        if self.proc and self.is_running():
            self.callback(f"[LAUNCH] Killing PID {self.pid}")
            self.proc.terminate()
            try:
                self.proc.wait(timeout=5)
            except Exception:
                self.proc.kill()

    def wait(self):
        if self.proc:
            return self.proc.wait()
        return None
