"""
Thank You Screen
Shown after successful activation
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QWidget, QTextEdit
)
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QFont


class ThankYouScreen(QDialog):
    """
    Thank you screen — after activation
    Honors the user for trying DXG
    """

    continue_clicked = Signal()

    def __init__(self, license_info=None, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Welcome to DXG")
        self.resize(750, 620)
        self.setStyleSheet("QDialog { background-color: #1e1e1e; }")

        self.license_info = license_info
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(45, 30, 45, 30)
        layout.setSpacing(15)

        # ============ HEADER ============
        thanks = QLabel("Thank You!")
        thanks.setFont(QFont("Consolas", 40, QFont.Bold))
        thanks.setStyleSheet("color: #4ec9b0;")
        thanks.setAlignment(Qt.AlignCenter)
        layout.addWidget(thanks)

        sub = QLabel("for choosing DXG")
        sub.setFont(QFont("Segoe UI", 14))
        sub.setStyleSheet("color: #858585;")
        sub.setAlignment(Qt.AlignCenter)
        layout.addWidget(sub)

        # ============ MESSAGE ============
        msg_frame = QFrame()
        msg_frame.setStyleSheet("""
            QFrame {
                background-color: #252526;
                border: 1px solid #3e3e42;
                border-radius: 8px;
                padding: 20px;
            }
        """)
        ml = QVBoxLayout(msg_frame)

        text = QLabel(
            "You just unlocked one of the most advanced\n"
            "reverse engineering suites ever built.\n\n"
            "DXG PRO gives you:\n"
            "  • Complete IDA Pro 9.4 API\n"
            "  • Ghidra + RetDec decompilers\n"
            "  • Frida live instrumentation\n"
            "  • Python scripting console\n"
            "  • Function, XRefs, and Call graphs\n"
            "  • Source reconstruction engine\n"
            "  • Quantum Learning Graph\n"
            "  • And 80+ more features\n\n"
            "No limitations. No expiry. Yours forever."
        )
        text.setFont(QFont("Segoe UI", 11))
        text.setStyleSheet("color: #d4d4d4;")
        text.setAlignment(Qt.AlignLeft)
        text.setWordWrap(True)
        ml.addWidget(text)

        layout.addWidget(msg_frame)

        # ============ SPECIAL THANKS ============
        dev_frame = QFrame()
        dev_frame.setStyleSheet("""
            QFrame {
                background-color: #1a2e2a;
                border: 2px solid #4ec9b0;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        dl = QVBoxLayout(dev_frame)

        dev_lbl = QLabel("A personal message from the developer")
        dev_lbl.setFont(QFont("Segoe UI", 9, QFont.Bold))
        dev_lbl.setStyleSheet("color: #4ec9b0;")
        dev_lbl.setAlignment(Qt.AlignCenter)
        dl.addWidget(dev_lbl)

        msg = QLabel(
            "\"Thank you for taking the time to install DXG.\n\n"
            "Building this was a journey, and every user who\n"
            "tries it means the world to me.\n\n"
            "I hope DXG helps you understand games and software\n"
            "in ways that no other tool can.\n\n"
            "Enjoy — and happy reverse engineering!\""
        )
        msg.setFont(QFont("Consolas", 10))
        msg.setStyleSheet("color: #dcdcaa;")
        msg.setAlignment(Qt.AlignCenter)
        msg.setWordWrap(True)
        dl.addWidget(msg)

        sig = QLabel("— miui")
        sig.setFont(QFont("Consolas", 12, QFont.Bold))
        sig.setStyleSheet("color: #ffffff;")
        sig.setAlignment(Qt.AlignRight)
        dl.addWidget(sig)

        discord = QLabel("Discord: miui.1")
        discord.setFont(QFont("Consolas", 10))
        discord.setStyleSheet("color: #4ec9b0;")
        discord.setAlignment(Qt.AlignRight)
        dl.addWidget(discord)

        layout.addWidget(dev_frame)

        layout.addStretch()

        # ============ BUTTON ============
        btn = QPushButton("Start Using DXG")
        btn.setStyleSheet("""
            QPushButton {
                background-color: #0e7a0e;
                color: white;
                border: none;
                padding: 14px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 13pt;
            }
            QPushButton:hover { background-color: #1a9a1a; }
        """)
        btn.clicked.connect(self._continue)
        layout.addWidget(btn)

        # Auto-continue after 15 seconds
        QTimer.singleShot(15000, self._continue)

    def _continue(self):
        self.continue_clicked.emit()
        self.accept()
