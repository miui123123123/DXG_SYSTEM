"""
Plugins Dialog - IDA Pro style plugin manager
"""
import os
from pathlib import Path

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QListWidget,
    QListWidgetItem, QPushButton, QTextEdit, QSplitter, QWidget,
    QMessageBox, QFileDialog, QLineEdit, QGroupBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon

try:
    from .icons_helper import load_icon
except ImportError:
    def load_icon(name, size=16):
        return QIcon()


class PluginsDialog(QDialog):
    """Plugin manager like IDA Pro"""

    def __init__(self, parent_window=None):
        super().__init__(parent_window)
        self.window = parent_window
        self.setWindowTitle("DXG Plugins")
        self.resize(800, 550)

        if parent_window:
            self.setStyleSheet(parent_window.styleSheet())

        self.plugins = []
        self._load_plugins()

        self._build()

    def _load_plugins(self):
        """Load plugins from app/extensions/"""
        base = Path(__file__).resolve().parent.parent.parent
        plugins_dir = base / "app" / "extensions"
        plugins_dir.mkdir(parents=True, exist_ok=True)

        for py in plugins_dir.glob("*.py"):
            if py.name.startswith("_"):
                continue
            self.plugins.append({
                "name": py.stem,
                "path": str(py),
                "enabled": True,
                "size": py.stat().st_size,
            })

        # Also check built-in extensions
        builtin_dir = base / "src" / "core"
        if builtin_dir.exists():
            for py in builtin_dir.glob("v*_extensions.py"):
                self.plugins.append({
                    "name": py.stem,
                    "path": str(py),
                    "enabled": True,
                    "size": py.stat().st_size,
                    "builtin": True,
                })

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        # Title
        title = QLabel("Plugin Manager")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setStyleSheet("color: #4ec9b0; padding: 5px;")
        layout.addWidget(title)

        # Splitter
        splitter = QSplitter(Qt.Horizontal)

        # Left: plugin list
        left = QWidget()
        left_layout = QVBoxLayout(left)
        left_layout.setContentsMargins(0, 0, 0, 0)

        # Search
        self.search = QLineEdit()
        self.search.setPlaceholderText("Search plugins...")
        self.search.textChanged.connect(self._filter)
        left_layout.addWidget(self.search)

        # List
        self.plugin_list = QListWidget()
        self.plugin_list.setStyleSheet("""
            QListWidget {
                font-family: Consolas;
                background-color: #252526;
                border: 1px solid #3e3e42;
            }
            QListWidget::item {
                padding: 6px;
            }
            QListWidget::item:selected {
                background-color: #094771;
            }
        """)
        self.plugin_list.itemClicked.connect(self._on_select)
        left_layout.addWidget(self.plugin_list)

        # Buttons
        btn_layout = QHBoxLayout()

        enable_btn = QPushButton("Enable")
        enable_btn.clicked.connect(self._enable)
        btn_layout.addWidget(enable_btn)

        disable_btn = QPushButton("Disable")
        disable_btn.clicked.connect(self._disable)
        btn_layout.addWidget(disable_btn)

        left_layout.addLayout(btn_layout)

        splitter.addWidget(left)

        # Right: plugin details
        right = QWidget()
        right_layout = QVBoxLayout(right)
        right_layout.setContentsMargins(0, 0, 0, 0)

        # Info
        info_group = QGroupBox("Plugin Info")
        info_layout = QVBoxLayout(info_group)

        self.name_label = QLabel("(no plugin selected)")
        self.name_label.setFont(QFont("Segoe UI", 11, QFont.Bold))
        self.name_label.setStyleSheet("color: #dcdcaa;")
        info_layout.addWidget(self.name_label)

        self.path_label = QLabel("")
        self.path_label.setStyleSheet("color: #858585; font-size: 9pt;")
        self.path_label.setWordWrap(True)
        info_layout.addWidget(self.path_label)

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #4ec9b0; font-size: 9pt;")
        info_layout.addWidget(self.status_label)

        right_layout.addWidget(info_group)

        # Description
        desc_group = QGroupBox("Description")
        desc_layout = QVBoxLayout(desc_group)

        self.desc_text = QTextEdit()
        self.desc_text.setReadOnly(True)
        self.desc_text.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #3e3e42;
                font-family: Consolas;
            }
        """)
        desc_layout.addWidget(self.desc_text)

        right_layout.addWidget(desc_group)

        # Buttons
        right_btns = QHBoxLayout()

        reload_btn = QPushButton("Reload")
        reload_btn.clicked.connect(self._reload)
        right_btns.addWidget(reload_btn)

        install_btn = QPushButton("Install...")
        install_btn.clicked.connect(self._install)
        right_btns.addWidget(install_btn)

        right_layout.addLayout(right_btns)

        splitter.addWidget(right)
        splitter.setSizes([350, 450])

        layout.addWidget(splitter)

        # Bottom buttons
        bottom = QHBoxLayout()
        bottom.addStretch()

        close_btn = QPushButton("Close")
        close_btn.clicked.connect(self.accept)
        bottom.addWidget(close_btn)

        layout.addLayout(bottom)

        # Populate
        self._refresh()

    def _refresh(self):
        """Refresh plugin list"""
        self.plugin_list.clear()

        for p in self.plugins:
            status = "✓" if p.get("enabled", True) else "✗"
            builtin = " [built-in]" if p.get("builtin") else ""
            item = QListWidgetItem(f"{status} {p['name']}{builtin}")
            item.setData(Qt.UserRole, p)
            self.plugin_list.addItem(item)

    def _filter(self, text):
        """Filter plugins"""
        text = text.lower()
        for i in range(self.plugin_list.count()):
            item = self.plugin_list.item(i)
            item.setHidden(text not in item.text().lower())

    def _on_select(self, item):
        """Plugin selected"""
        p = item.data(Qt.UserRole)
        if not p:
            return

        self.name_label.setText(p["name"])
        self.path_label.setText(f"Path: {p['path']}")
        self.status_label.setText(
            f"Status: {'Enabled' if p.get('enabled', True) else 'Disabled'}\n"
            f"Size: {p.get('size', 0):,} bytes"
        )

        # Read description
        try:
            with open(p["path"], "r", encoding="utf-8", errors="ignore") as f:
                content = f.read(2000)

            # Extract docstring
            import re
            doc = re.search(r'"""(.*?)"""', content, re.DOTALL)
            if doc:
                self.desc_text.setPlainText(doc.group(1).strip())
            else:
                self.desc_text.setPlainText(content[:1000])
        except Exception as e:
            self.desc_text.setPlainText(f"Error: {e}")

    def _enable(self):
        item = self.plugin_list.currentItem()
        if item:
            p = item.data(Qt.UserRole)
            p["enabled"] = True
            self._refresh()

    def _disable(self):
        item = self.plugin_list.currentItem()
        if item:
            p = item.data(Qt.UserRole)
            if p.get("builtin"):
                QMessageBox.warning(self, "Cannot Disable",
                    "Built-in extensions cannot be disabled.")
                return
            p["enabled"] = False
            self._refresh()

    def _reload(self):
        self.plugins = []
        self._load_plugins()
        self._refresh()
        QMessageBox.information(self, "Reloaded",
            f"Loaded {len(self.plugins)} plugins.")

    def _install(self):
        """Install plugin from file"""
        path, _ = QFileDialog.getOpenFileName(
            self, "Install Plugin",
            "", "Python Files (*.py)"
        )
        if path:
            try:
                base = Path(__file__).resolve().parent.parent.parent
                dest = base / "app" / "extensions" / Path(path).name
                import shutil
                shutil.copy(path, dest)
                QMessageBox.information(self, "Installed",
                    f"Plugin installed: {dest.name}")
                self._reload()
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))
