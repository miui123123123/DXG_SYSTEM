"""
Hex Panel - Interactive hex viewer
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPlainTextEdit
from PySide6.QtGui import QFont, QTextCursor
from PySide6.QtCore import Qt


class HexPanel(QWidget):
    """Hex dump viewer"""

    def __init__(self, parent_window=None):
        super().__init__(parent_window)
        self.window = parent_window
        self.current_addr = 0

        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Title
        title_bar = QWidget()
        title_bar.setStyleSheet("background-color: #2d2d30;")
        title_bar.setFixedHeight(24)

        tl = QHBoxLayout(title_bar)
        tl.setContentsMargins(8, 0, 8, 0)

        title = QLabel("🔢 Hex View")
        title.setStyleSheet("color: #4ec9b0; font-weight: bold;")
        tl.addWidget(title)
        tl.addStretch()

        self.addr_label = QLabel("0x00000000")
        self.addr_label.setStyleSheet("color: #dcdcaa; font-family: Consolas;")
        tl.addWidget(self.addr_label)

        layout.addWidget(title_bar)

        # Text
        self.text = QPlainTextEdit()
        self.text.setReadOnly(True)
        self.text.setFont(QFont("Consolas", 9))
        self.text.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.text.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1a1a1a;
                color: #d4d4d4;
                border: none;
                padding: 4px;
                selection-background-color: #094771;
            }
        """)

        layout.addWidget(self.text)

    def set_bytes(self, data, base_addr=0):
        """Display hex dump"""
        self.current_addr = base_addr

        lines = []
        for i in range(0, len(data), 16):
            row_addr = base_addr + i
            chunk = data[i:i+16]

            hex_part = " ".join(f"{b:02x}" for b in chunk)
            hex_part = hex_part.ljust(48)

            ascii_part = "".join(
                chr(b) if 32 <= b < 127 else "."
                for b in chunk
            )

            lines.append(
                f"{row_addr:016x}  {hex_part}  │{ascii_part}│"
            )

        self.text.setPlainText("\n".join(lines))
        self.addr_label.setText(f"0x{base_addr:08x}")

        # Scroll to top
        cursor = self.text.textCursor()
        cursor.movePosition(QTextCursor.Start)
        self.text.setTextCursor(cursor)
