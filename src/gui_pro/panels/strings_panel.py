"""
Strings Panel - Live with filters
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QLabel,
    QTreeWidget, QTreeWidgetItem, QHeaderView, QComboBox
)
from PySide6.QtGui import QFont, QColor
from PySide6.QtCore import Qt, Signal
import re


class StringsPanel(QWidget):
    """Live strings panel"""

    string_clicked = Signal(dict)

    def __init__(self, parent_window=None):
        super().__init__(parent_window)
        self.window = parent_window
        self.strings = []
        self.filtered = []

        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        # ============ FILTER BAR ============
        filter_widget = QWidget()
        filter_widget.setStyleSheet("background-color: #252526;")
        filter_layout = QHBoxLayout(filter_widget)
        filter_layout.setContentsMargins(4, 4, 4, 2)
        filter_layout.setSpacing(4)

        search_icon = QLabel("🔍")
        search_icon.setStyleSheet("color: #dcdcaa; padding: 0 4px;")
        filter_layout.addWidget(search_icon)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Filter strings...")
        self.search.textChanged.connect(self._filter)
        filter_layout.addWidget(self.search, 1)

        layout.addWidget(filter_widget)

        # ============ TYPE FILTER ============
        type_widget = QWidget()
        type_widget.setStyleSheet("background-color: #252526;")
        type_layout = QHBoxLayout(type_widget)
        type_layout.setContentsMargins(4, 0, 4, 2)
        type_layout.setSpacing(4)

        type_label = QLabel("Type:")
        type_label.setStyleSheet("color: #858585; font-size: 8pt;")
        type_layout.addWidget(type_label)

        self.type_combo = QComboBox()
        self.type_combo.addItems(["All", "URLs", "Emails", "Paths", "IPs", "Config"])
        self.type_combo.currentTextChanged.connect(self._filter)
        type_layout.addWidget(self.type_combo)

        layout.addWidget(type_widget)

        # ============ TREE ============
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Address", "String"])
        self.tree.setColumnWidth(0, 90)
        self.tree.setFont(QFont("Consolas", 9))
        self.tree.setRootIsDecorated(False)
        self.tree.setAlternatingRowColors(False)
        self.tree.setUniformRowHeights(True)

        self.tree.setStyleSheet("""
            QTreeWidget {
                background-color: #252526;
                color: #ce9178;
                border: none;
                outline: none;
            }
            QTreeWidget::item {
                padding: 2px 4px;
            }
            QTreeWidget::item:selected {
                background-color: #094771;
                color: #ffffff;
            }
            QTreeWidget::item:hover {
                background-color: #2a2d2e;
            }
            QHeaderView::section {
                background-color: #2d2d30;
                color: #ffffff;
                padding: 4px;
                border: none;
                border-right: 1px solid #3e3e42;
                border-bottom: 1px solid #3e3e42;
            }
        """)

        header = self.tree.header()
        header.setStretchLastSection(True)

        layout.addWidget(self.tree)

        self.tree.itemClicked.connect(self._on_click)

    def load_strings(self, strings):
        """Load strings"""
        self.strings = strings or []
        self._refresh()

    def _refresh(self, query=""):
        """Refresh tree"""
        self.tree.clear()
        q = query.lower().strip()

        # Type patterns
        patterns = {
            "URLs": r"https?://",
            "Emails": r"[a-z0-9._%+-]+@[a-z0-9.-]+\.[a-z]{2,}",
            "Paths": r"[A-Z]:\\|/usr/|/opt/",
            "IPs": r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}",
            "Config": r"\.(ini|cfg|conf|json|xml|yaml)",
        }

        filter_type = self.type_combo.currentText()
        pattern = patterns.get(filter_type)

        count = 0
        for s in self.strings:
            text = s.get("str", "") if isinstance(s, dict) else str(s)
            addr = s.get("addr", "?") if isinstance(s, dict) else "?"

            if q and q not in text.lower():
                continue

            if pattern and not re.search(pattern, text, re.IGNORECASE):
                continue

            item = QTreeWidgetItem([str(addr), text[:200]])

            # Color by type
            if pattern or "http" in text.lower():
                item.setForeground(1, QColor("#4ec9b0"))
            elif text.startswith("/") or "\\" in text:
                item.setForeground(1, QColor("#569cd6"))

            item.setData(0, Qt.UserRole, s)
            self.tree.addTopLevelItem(item)
            count += 1
            if count >= 5000:
                break

    def _filter(self):
        self._refresh(self.search.text())

    def _on_click(self, item, col):
        data = item.data(0, Qt.UserRole)
        if data:
            self.string_clicked.emit(data)
