"""
Game Manager - Manages per-game folders and settings
"""
import json
import hashlib
from datetime import datetime
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class GameManager:
    """Each game gets its own folder with all analysis"""

    def __init__(self):
        self.games_dir = DXG_ROOT / "games"
        self.games_dir.mkdir(parents=True, exist_ok=True)

    def sanitize_name(self, name):
        return "".join(c if c.isalnum() or c in "-_" else "_" for c in name)

    def get_game_folder(self, exe_path):
        """Get or create folder for a game based on exe path"""
        exe_path = Path(exe_path).resolve()
        game_name = exe_path.stem
        safe_name = self.sanitize_name(game_name)

        # Add short hash to avoid collisions
        h = hashlib.md5(str(exe_path).encode()).hexdigest()[:8]
        folder_name = f"{safe_name}_{h}"
        folder = self.games_dir / folder_name

        folder.mkdir(parents=True, exist_ok=True)
        for sub in ["sessions", "reports", "source", "source/decompiled",
                    "source/cleaned", "dlls", "call_trees", "rtti", "logs"]:
            (folder / sub).mkdir(parents=True, exist_ok=True)

        return folder

    def save_config(self, exe_path, config_data):
        """Save game configuration"""
        folder = self.get_game_folder(exe_path)
        config_file = folder / "config.json"

        existing = {}
        if config_file.exists():
            try:
                existing = json.loads(config_file.read_text(encoding="utf-8"))
            except Exception:
                pass

        existing.update(config_data)
        existing["exe_path"] = str(exe_path)
        existing["last_updated"] = datetime.now().isoformat()

        config_file.write_text(
            json.dumps(existing, indent=2, default=str),
            encoding="utf-8"
        )
        return config_file

    def load_config(self, exe_path):
        """Load game configuration"""
        folder = self.get_game_folder(exe_path)
        config_file = folder / "config.json"
        if config_file.exists():
            try:
                return json.loads(config_file.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {}

    def list_games(self):
        """List all games with configs"""
        games = []
        for folder in self.games_dir.iterdir():
            if not folder.is_dir():
                continue
            config_file = folder / "config.json"
            if config_file.exists():
                try:
                    cfg = json.loads(config_file.read_text(encoding="utf-8"))
                    games.append({
                        "folder": str(folder),
                        "name": cfg.get("game_name", folder.name),
                        "exe": cfg.get("exe_path", ""),
                        "last_run": cfg.get("last_run", ""),
                    })
                except Exception:
                    pass
        return games

    def mark_run(self, exe_path):
        """Mark game as run now"""
        folder = self.get_game_folder(exe_path)
        config_file = folder / "config.json"
        if config_file.exists():
            try:
                cfg = json.loads(config_file.read_text(encoding="utf-8"))
                cfg["last_run"] = datetime.now().isoformat()
                cfg["run_count"] = cfg.get("run_count", 0) + 1
                config_file.write_text(json.dumps(cfg, indent=2), encoding="utf-8")
            except Exception:
                pass

    def save_analysis(self, exe_path, name, data):
        """Save an analysis result in the game folder"""
        folder = self.get_game_folder(exe_path)
        out = folder / "reports" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(data, indent=2, default=str), encoding="utf-8")
        return out
