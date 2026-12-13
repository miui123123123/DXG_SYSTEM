"""Exporter - Saves everything to DXG root"""
import json
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class Exporter:
    def __init__(self):
        self.root = DXG_ROOT
        self.session_id = datetime.now().strftime("%Y%m%d_%H%M%S")
        self.session_dir = self.root / "dumps" / self.session_id
        self.session_dir.mkdir(parents=True, exist_ok=True)

    def save(self, name, data, subfolder=""):
        target = self.session_dir
        if subfolder:
            target = target / subfolder
            target.mkdir(parents=True, exist_ok=True)
        p = target / name
        if isinstance(data, (dict, list)):
            p.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        else:
            p.write_text(str(data), encoding="utf-8")
        return p

    def save_hex(self, addr, data):
        return self.save(f"hex_{addr:x}.txt", data.hex(), "hex")

    def save_source_like(self, addr, asm_lines, name="func"):
        txt = f"; Function @ 0x{addr:x}\n" + "\n".join(asm_lines)
        return self.save(f"{name}_{addr:x}.asm", txt, "source")

    def save_clicks(self, clicks):
        lines = []
        for c in clicks:
            lines.append(
                f"[{c.get('ts')}] vkey={c.get('vkey')} "
                f"bt={c.get('backtrace', [])[:3]}"
            )
        return self.save("clicks.log", "\n".join(lines), "clicks")

    def save_hooks(self, events):
        return self.save("hook_events.json", events, "hooks")

    def finalize(self, meta):
        self.save("_meta.json", meta)
        print(f"[+] Session saved: {self.session_dir}")
        return self.session_dir
