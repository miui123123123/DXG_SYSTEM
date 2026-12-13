"""
Output Panel - Log messages
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QPlainTextEdit, QLabel, QHBoxLayout
from PySide6.QtGui import QFont, QTextCursor
from PySide6.QtCore import Qt


class OutputPanel(QWidget):
    """Output/log panel"""

    def __init__(self, parent_window=None):
        super().__init__(parent_window)
        self.window = parent_window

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

        title = QLabel("📜 Output")
        title.setStyleSheet("color: #dcdcaa; font-weight: bold;")
        tl.addWidget(title)
        tl.addStretch()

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
            }
        """)

        layout.addWidget(self.text)

    def log(self, msg):
        """Add message to log"""
        self.text.appendPlainText(str(msg))
        # Auto-scroll
        cursor = self.text.textCursor()
        cursor.movePosition(QTextCursor.End)
        self.text.setTextCursor(cursor)

    def clear(self):
        self.text.clear()
