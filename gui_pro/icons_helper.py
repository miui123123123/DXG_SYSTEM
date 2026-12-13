"""
Icons Helper - Load SVG icons as QIcon
"""
from pathlib import Path
from PySide6.QtGui import QIcon, QPixmap, QPainter, QColor
from PySide6.QtSvg import QSvgRenderer
from PySide6.QtCore import QByteArray, Qt


ICONS_DIR = Path(__file__).resolve().parent / "icons"


def load_icon(name, size=24, color="#d4d4d4"):
    """
    Load SVG icon and colorize it
    name: filename without .svg (e.g., "scan")
    """
    svg_path = ICONS_DIR / f"{name}.svg"
    if not svg_path.exists():
        return QIcon()
    
    # Read SVG
    svg_data = svg_path.read_text(encoding="utf-8")
    
    # Replace stroke color
    svg_data = svg_data.replace('stroke="currentColor"', f'stroke="{color}"')
    svg_data = svg_data.replace('stroke="black"', f'stroke="{color}"')
    
    # Render to pixmap
    renderer = QSvgRenderer(QByteArray(svg_data.encode()))
    pixmap = QPixmap(size, size)
    pixmap.fill(Qt.transparent)
    
    painter = QPainter(pixmap)
    renderer.render(painter)
    painter.end()
    
    return QIcon(pixmap)


def get_icon(name):
    """Get icon by name (cached)"""
    global _icon_cache
    if "_icon_cache" not in globals():
        _icon_cache = {}
    
    if name not in _icon_cache:
        _icon_cache[name] = load_icon(name)
    
    return _icon_cache[name]
