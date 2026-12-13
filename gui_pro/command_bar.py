"""
Command Bar - IDA Pro command line interface
"""
from PySide6.QtWidgets import QWidget, QHBoxLayout, QLabel, QLineEdit
from PySide6.QtGui import QFont
from PySide6.QtCore import Signal


class DXGCommandBar(QWidget):
    """IDA Pro-style command bar"""

    command_entered = Signal(str)

    def __init__(self, parent_window):
        super().__init__(parent_window)
        self.window = parent_window
        self.history = []
        self.history_pos = -1

        self._build()

    def _build(self):
        self.setStyleSheet("""
            QWidget {
                background-color: #2d2d30;
                border-top: 1px solid #3e3e42;
            }
            QLabel {
                color: #4ec9b0;
                font-weight: bold;
                padding: 0 5px;
            }
            QLineEdit {
                background-color: #2d2d30;
                color: #d4d4d4;
                border: none;
                padding: 5px 8px;
                font-family: Consolas;
            }
        """)

        layout = QHBoxLayout(self)
        layout.setContentsMargins(8, 3, 8, 3)
        layout.setSpacing(4)

        # Prompt
        prompt = QLabel(":")
        prompt.setFont(QFont("Consolas", 11, QFont.Bold))
        layout.addWidget(prompt)

        # Input
        self.input = QLineEdit()
        self.input.setPlaceholderText("Type :help for commands · :goto 401000 · :find 48 8B")
        self.input.returnPressed.connect(self._on_submit)
        layout.addWidget(self.input)

        # Hint
        hint = QLabel(":help")
        hint.setStyleSheet("color: #858585; padding: 0 8px;")
        layout.addWidget(hint)

    def _on_submit(self):
        cmd = self.input.text().strip()
        self.input.clear()

        if not cmd:
            return

        # History
        self.history.append(cmd)
        self.history_pos = len(self.history)

        # Emit
        self.command_entered.emit(cmd)

    def focus(self):
        """Focus input"""
        self.input.setFocus()

    def keyPressEvent(self, event):
        """Handle up/down for history"""
        from PySide6.QtCore import Qt

        if event.key() == Qt.Key_Up:
            if self.history and self.history_pos > 0:
                self.history_pos -= 1
                self.input.setText(self.history[self.history_pos])
        elif event.key() == Qt.Key_Down:
            if self.history_pos < len(self.history) - 1:
                self.history_pos += 1
                self.input.setText(self.history[self.history_pos])
            else:
                self.input.clear()
        else:
            super().keyPressEvent(event)
