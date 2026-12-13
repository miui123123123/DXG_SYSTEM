"""
Navigation Bar - IDA Pro style address bar
"""
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QLineEdit, QToolButton, QLabel,
    QSizePolicy, QComboBox
)
from PySide6.QtCore import Signal, Qt, QSize
from PySide6.QtGui import QFont, QIcon

try:
    from ..icons_helper import load_icon
except ImportError:
    def load_icon(name, size=16):
        return QIcon()


class NavigationBar(QWidget):
    """
    IDA Pro-style navigation bar with:
    - Address input
    - Function dropdown
    - Back/Forward buttons
    - Search
    """

    address_entered = Signal(str)
    back_clicked = Signal()
    forward_clicked = Signal()
    search_clicked = Signal()

    def __init__(self, parent_window=None):
        super().__init__(parent_window)
        self.window = parent_window
        self.setObjectName("NavBar")
        self.setFixedHeight(36)

        self._build()

    def _build(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(4)

        # ============ Address label ============
        addr_label = QLabel("Address:")
        addr_label.setStyleSheet(
            "color: #858585; font-size: 9pt; padding: 0 4px;"
        )
        layout.addWidget(addr_label)

        # ============ Address input ============
        self.address_input = QLineEdit()
        self.address_input.setPlaceholderText("0x401000 or function name")
        self.address_input.setFont(QFont("Consolas", 10))
        self.address_input.setFixedWidth(200)
        self.address_input.returnPressed.connect(self._on_address_enter)
        layout.addWidget(self.address_input)

        # ============ Go button ============
        go_btn = QToolButton()
        go_btn.setText("→")
        go_btn.setToolTip("Go to address")
        go_btn.clicked.connect(self._on_address_enter)
        go_btn.setStyleSheet("""
            QToolButton {
                background-color: #2d2d30;
                color: #4ec9b0;
                border: 1px solid #3e3e42;
                border-radius: 3px;
                padding: 4px 10px;
                font-weight: bold;
            }
            QToolButton:hover {
                background-color: #094771;
                border-color: #007acc;
            }
        """)
        layout.addWidget(go_btn)

        # ============ Separator ============
        sep = QLabel("│")
        sep.setStyleSheet("color: #3e3e42; padding: 0 8px;")
        layout.addWidget(sep)

        # ============ Back/Forward ============
        self.back_btn = self._nav_btn("back", "Back (Alt+Left)", self.back_clicked.emit)
        layout.addWidget(self.back_btn)

        self.forward_btn = self._nav_btn("forward", "Forward (Alt+Right)", self.forward_clicked.emit)
        layout.addWidget(self.forward_btn)

        # ============ Separator ============
        sep2 = QLabel("│")
        sep2.setStyleSheet("color: #3e3e42; padding: 0 8px;")
        layout.addWidget(sep2)

        # ============ Search box ============
        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search functions, strings, symbols...")
        self.search_input.setFont(QFont("Consolas", 9))
        self.search_input.setMinimumWidth(200)
        self.search_input.textChanged.connect(self._on_search_changed)
        layout.addWidget(self.search_input, 1)  # stretch

        # ============ Go to function ============
        func_label = QLabel("→ Function:")
        func_label.setStyleSheet("color: #858585; padding: 0 4px;")
        layout.addWidget(func_label)

        self.func_combo = QComboBox()
        self.func_combo.setMinimumWidth(180)
        self.func_combo.setFont(QFont("Consolas", 9))
        self.func_combo.currentTextChanged.connect(self._on_func_selected)
        layout.addWidget(self.func_combo)

    def _nav_btn(self, icon_name, tooltip, handler):
        """Create navigation button"""
        btn = QToolButton()
        btn.setIcon(load_icon(icon_name, 16))
        btn.setToolTip(tooltip)
        btn.clicked.connect(handler)
        btn.setStyleSheet("""
            QToolButton {
                background-color: transparent;
                border: 1px solid transparent;
                border-radius: 3px;
                padding: 4px;
            }
            QToolButton:hover {
                background-color: #3e3e42;
                border: 1px solid #3e3e42;
            }
            QToolButton:pressed {
                background-color: #094771;
            }
        """)
        return btn

    def _on_address_enter(self):
        text = self.address_input.text().strip()
        if text:
            self.address_entered.emit(text)

    def _on_func_selected(self, text):
        if text:
            self.address_entered.emit(text)

    def _on_search_changed(self, text):
        pass  # Hook up if needed

    def set_address(self, addr):
        """Update address display"""
        if isinstance(addr, int):
            self.address_input.setText(f"0x{addr:x}")
        else:
            self.address_input.setText(str(addr))

    def load_functions(self, functions):
        """Populate function dropdown"""
        self.func_combo.clear()
        self.func_combo.addItem("(select function)")

        for f in functions[:500]:
            name = f.get("name", "?")
            addr = f.get("addr", "?")
            self.func_combo.addItem(f"{addr} - {name}")
