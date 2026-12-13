"""Frida Orchestrator - Manages multiple scripts & sessions"""
import time
import threading
from pathlib import Path
from .frida_engine import FridaEngine


class FridaOrchestrator:
    def __init__(self, on_message=None):
        self.engine = FridaEngine(on_message=on_message)
        self.active_scripts = {}
        self.sessions = []
        self.event_buffer = []
        self.buffer_lock = threading.Lock()

    def attach(self, target):
        self.engine.attach(target)
        return self.engine

    def load_multiple(self, hooks):
        """hooks = [{"file": "x.js", "vars": {...}, "name": "label"}, ...]"""
        for h in hooks:
            try:
                script = self.engine.load_hook(h["file"], h.get("vars", {}))
                self.active_scripts[h["name"]] = script
                print(f"[ORCH] Loaded: {h['name']}")
            except Exception as e:
                print(f"[ORCH] Failed {h['name']}: {e}")

    def buffer_event(self, evt):
        with self.buffer_lock:
            self.event_buffer.append(evt)
            if len(self.event_buffer) > 100000:
                self.event_buffer = self.event_buffer[-50000:]

    def export_all(self, path):
        self.engine.export_events(path)
        return path

    def stop_all(self):
        self.engine.unload_all()
        self.engine.detach()
