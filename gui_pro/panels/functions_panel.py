"""
Functions Panel - Tree of functions with search
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLineEdit, QTreeWidget,
    QTreeWidgetItem, QHeaderView, QLabel
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QFont, QColor


class FunctionsPanel(QWidget):
    """Functions tree with filter"""

    function_clicked = Signal(dict)
    function_double_clicked = Signal(dict)

    def __init__(self, parent_window=None):
        super().__init__(parent_window)
        self.window = parent_window
        self.functions = []

        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        # Search bar
        search_layout = QHBoxLayout()
        search_layout.setContentsMargins(4, 4, 4, 2)

        search_label = QLabel("🔍")
        search_label.setStyleSheet("color: #4ec9b0; padding: 0 4px;")
        search_layout.addWidget(search_label)

        self.search = QLineEdit()
        self.search.setPlaceholderText("Filter functions...")
        self.search.textChanged.connect(self._filter)
        search_layout.addWidget(self.search)

        layout.addLayout(search_layout)

        # Tree
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Address", "Name", "Source"])
        self.tree.setColumnWidth(0, 90)
        self.tree.setColumnWidth(1, 200)
        self.tree.setColumnWidth(2, 40)
        self.tree.setFont(QFont("Consolas", 9))
        self.tree.setRootIsDecorated(False)
        self.tree.setAlternatingRowColors(False)
        self.tree.setUniformRowHeights(True)

        # Style
        self.tree.setStyleSheet("""
            QTreeWidget {
                background-color: #252526;
                color: #d4d4d4;
                border: none;
                outline: none;
            }
            QTreeWidget::item {
                padding: 2px 4px;
            }
            QTreeWidget::item:selected {
                background-color: #094771;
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

        # Headers
        header = self.tree.header()
        header.setStretchLastSection(False)
        header.setSectionResizeMode(1, QHeaderView.Stretch)

        layout.addWidget(self.tree)

        # Signals
        self.tree.itemClicked.connect(self._on_click)
        self.tree.itemDoubleClicked.connect(self._on_double_click)

    def load_functions(self, functions):
        """Load functions list"""
        self.functions = functions or []
        self._refresh()

    def _refresh(self, filter_text=""):
        """Refresh the tree"""
        self.tree.clear()
        q = filter_text.lower().strip()

        count = 0
        for f in self.functions[:10000]:
            name = str(f.get("name", "?"))
            addr = str(f.get("addr", "?"))

            if q and q not in name.lower() and q not in addr.lower():
                continue

            # Source icon
            source = f.get("source", "")
            if "rtti" in source.lower():
                icon = "🎯"
            elif "symbol" in source.lower():
                icon = "🏷️"
            elif "magic" in source.lower():
                icon = "🔮"
            elif "user" in source.lower():
                icon = "👤"
            else:
                icon = "📄"

            item = QTreeWidgetItem([addr, name, icon])
            item.setData(0, Qt.UserRole, f)

            # Color by source
            if icon == "🎯":
                item.setForeground(1, QColor("#4ec9b0"))
            elif icon == "🏷️":
                item.setForeground(1, QColor("#dcdcaa"))
            elif icon == "🔮":
                item.setForeground(1, QColor("#c586c0"))

            self.tree.addTopLevelItem(item)
            count += 1

            if count >= 5000:
                break

    def _filter(self, text):
        self._refresh(text)

    def _on_click(self, item, col):
        data = item.data(0, Qt.UserRole)
        if data:
            self.function_clicked.emit(data)

    def _on_double_click(self, item, col):
        data = item.data(0, Qt.UserRole)
        if data:
            self.function_double_clicked.emit(data)
