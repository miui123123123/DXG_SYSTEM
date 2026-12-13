"""Frida Engine - Live Hook & Source Extraction"""
import json
from pathlib import Path

try:
    import frida
    HAS_FRIDA = True
except ImportError:
    HAS_FRIDA = False


HOOKS_DIR = Path(__file__).resolve().parent.parent / "hooks"


class FridaEngine:
    def __init__(self, on_message=None):
        self.device = None
        self.session = None
        self.scripts = []
        self.pid = None
        self.on_message = on_message or (lambda m, d: print(f"[FRIDA] {m}"))
        self.events = []

    def connect(self):
        if not HAS_FRIDA:
            raise RuntimeError("frida not installed")
        self.device = frida.get_local_device()
        return self.device

    def attach(self, target):
        if not self.device:
            self.connect()
        self.session = self.device.attach(target)
        self.pid = target if isinstance(target, int) else None
        return self.session

    def load_hook(self, hook_name, replacements=None):
        path = HOOKS_DIR / hook_name
        if not path.exists():
            raise FileNotFoundError(f"Hook not found: {path}")
        code = path.read_text(encoding="utf-8")
        if replacements:
            for k, v in replacements.items():
                code = code.replace(f"{{{{{k}}}}}", str(v))
        script = self.session.create_script(code)
        script.on("message", self._on_msg)
        script.load()
        self.scripts.append(script)
        return script

    def _on_msg(self, message, data):
        if message.get("type") == "send":
            payload = message["payload"]
            self.events.append(payload)
            self.on_message(payload, data)
        elif message.get("type") == "error":
            print(f"[FRIDA ERROR] {message.get('stack', message)}")

    def unload_all(self):
        for s in self.scripts:
            try:
                s.unload()
            except Exception:
                pass
        self.scripts.clear()

    def detach(self):
        self.unload_all()
        if self.session:
            try:
                self.session.detach()
            except Exception:
                pass
        self.session = None

    def export_events(self, path):
        Path(path).write_text(
            json.dumps(self.events, indent=2, default=str), encoding="utf-8"
        )
