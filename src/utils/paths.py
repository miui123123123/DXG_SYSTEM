import os
import sys

DXG_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
APP_DATA = os.path.join(os.path.expanduser("~"), ".dxg_data")
RESOURCES_DIR = os.path.join(DXG_ROOT, "resources")
ICONS_DIR = os.path.join(RESOURCES_DIR, "icons")

os.makedirs(APP_DATA, exist_ok=True)
