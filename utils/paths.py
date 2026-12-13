import os
import sys
from pathlib import Path

IS_WINDOWS = sys.platform == "win32"
IS_TERMUX = "com.termux" in os.environ.get("PREFIX", "")

if IS_WINDOWS:
    DXG_ROOT = Path("C:/DXG")
elif IS_TERMUX:
    DXG_ROOT = Path("/storage/emulated/0/Download/DXG")
else:
    DXG_ROOT = Path.home() / "DXG"

APP_ROOT = Path(__file__).resolve().parent.parent.parent

SUBDIRS = ["dumps", "symbols", "hooks", "reports", "hex", "source", "clicks"]

def ensure_dirs():
    for s in SUBDIRS:
        (DXG_ROOT / s).mkdir(parents=True, exist_ok=True)

ensure_dirs()


# ============================================================
# Additional exports for advanced modules
# ============================================================
APP_DATA = APP_DATA if "APP_DATA" in dir() else (APP_ROOT / "app")

# Ensure exists
try:
    APP_DATA.mkdir(parents=True, exist_ok=True)
except Exception:
    pass

# Additional paths
CONFIG_DIR = APP_DATA / "config"
DATA_DIR = APP_DATA / "data"
FRIDA_DIR = APP_DATA / "frida"
EXTENSIONS_DIR = APP_DATA / "extensions"
OUTPUT_DIR = DXG_ROOT
LOGS_DIR = APP_DATA / "logs"
CACHE_DIR = APP_DATA / "cache"
