"""
License Activation — PRO Edition
With Skip button + Universal keys
"""
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QFrame, QMessageBox, QApplication
)
from PySide6.QtCore import Qt, Signal, QTimer
from PySide6.QtGui import QFont


class LicenseActivation(QDialog):
    """PRO activation dialog"""

    activated = Signal(dict)

    def __init__(self, license_manager, parent=None):
        super().__init__(parent)
        self.setWindowTitle("DXG PRO")
        self.resize(700, 660)
        self.setStyleSheet("QDialog { background-color: #1e1e1e; }")

        self.license_manager = license_manager
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(45, 25, 45, 25)
        layout.setSpacing(12)

        # ============ HEADER ============
        header = QLabel("DXG PRO")
        header.setFont(QFont("Consolas", 34, QFont.Bold))
        header.setStyleSheet("color: #4ec9b0;")
        header.setAlignment(Qt.AlignCenter)
        layout.addWidget(header)

        sub = QLabel("Professional Reverse Engineering Suite")
        sub.setFont(QFont("Segoe UI", 11))
        sub.setStyleSheet("color: #858585;")
        sub.setAlignment(Qt.AlignCenter)
        layout.addWidget(sub)

        # ============ OWNER ============
        owner_frame = QFrame()
        owner_frame.setStyleSheet("""
            QFrame {
                background-color: #1a2e2a;
                border: 2px solid #4ec9b0;
                border-radius: 8px;
                padding: 15px;
            }
        """)
        ol = QVBoxLayout(owner_frame)

        L = QLabel("Licensed to")
        L.setFont(QFont("Segoe UI", 9))
        L.setStyleSheet("color: #4ec9b0;")
        L.setAlignment(Qt.AlignCenter)
        ol.addWidget(L)

        N = QLabel("miui")
        N.setFont(QFont("Consolas", 22, QFont.Bold))
        N.setStyleSheet("color: #ffffff;")
        N.setAlignment(Qt.AlignCenter)
        ol.addWidget(N)

        D = QLabel("Discord: miui.1")
        D.setFont(QFont("Consolas", 11))
        D.setStyleSheet("color: #dcdcaa;")
        D.setAlignment(Qt.AlignCenter)
        ol.addWidget(D)

        layout.addWidget(owner_frame)

        # ============ INSTRUCTIONS ============
        info = QLabel("Choose any activation method:")
        info.setFont(QFont("Segoe UI", 11, QFont.Bold))
        info.setStyleSheet("color: #dcdcaa;")
        layout.addWidget(info)

        # OPTION 1: Skip (1-click)
        skip_btn = QPushButton("Skip & Use Full PRO Access")
        skip_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e7a0e;
                color: white;
                border: none;
                padding: 15px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 12pt;
            }
            QPushButton:hover { background-color: #1a9a1a; }
        """)
        skip_btn.clicked.connect(self._skip)
        layout.addWidget(skip_btn)

        # Hint
        hint = QLabel("Or enter any of: 1 · 2 · 3 · 4 · DXG-PRO-2026-FOREVER-FULL")
        hint.setFont(QFont("Segoe UI", 8))
        hint.setStyleSheet("color: #858585;")
        hint.setAlignment(Qt.AlignCenter)
        hint.setWordWrap(True)
        layout.addWidget(hint)

        # ============ KEY INPUT ============
        self.key_input = QLineEdit()
        self.key_input.setPlaceholderText("1")
        self.key_input.setFont(QFont("Consolas", 14))
        self.key_input.setAlignment(Qt.AlignCenter)
        self.key_input.setStyleSheet("""
            QLineEdit {
                background-color: #252526;
                color: #ffffff;
                border: 2px solid #3e3e42;
                border-radius: 5px;
                padding: 12px;
                font-size: 14pt;
                letter-spacing: 2px;
            }
            QLineEdit:focus {
                border: 2px solid #4ec9b0;
            }
        """)
        self.key_input.returnPressed.connect(self._try_activate)
        layout.addWidget(self.key_input)

        # ============ ACTIVATE ============
        activate_btn = QPushButton("ACTIVATE")
        activate_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c;
                color: white;
                border: none;
                padding: 12px;
                border-radius: 5px;
                font-weight: bold;
                font-size: 11pt;
            }
            QPushButton:hover { background-color: #1177bb; }
        """)
        activate_btn.clicked.connect(self._try_activate)
        layout.addWidget(activate_btn)

        # ============ STATUS ============
        self.status = QLabel("")
        self.status.setAlignment(Qt.AlignCenter)
        self.status.setStyleSheet("color: #f44747;")
        layout.addWidget(self.status)

        layout.addStretch()

        # ============ BOTTOM ============
        bottom = QHBoxLayout()

        help_btn = QPushButton("How it works?")
        help_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #dcdcaa;
                border: 1px solid #3e3e42;
                padding: 6px 15px;
                border-radius: 3px;
            }
            QPushButton:hover { background-color: #3e3e42; }
        """)
        help_btn.clicked.connect(self._show_help)
        bottom.addWidget(help_btn)

        bottom.addStretch()

        hw_btn = QPushButton("Get Personal Key")
        hw_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #4ec9b0;
                border: 1px solid #4ec9b0;
                padding: 6px 15px;
                border-radius: 3px;
            }
            QPushButton:hover { background-color: #1a2e2a; }
        """)
        hw_btn.clicked.connect(self._show_hardware)
        bottom.addWidget(hw_btn)

        layout.addLayout(bottom)

    def _skip(self):
        result = self.license_manager.skip_activation()
        if result["success"]:
            self.status.setStyleSheet("color: #4ec9b0;")
            self.status.setText("PRO access enabled")
            self.activated.emit(result["license"])
            QTimer.singleShot(600, self.accept)

    def _try_activate(self):
        key = self.key_input.text().strip().upper()
        if not key:
            self.status.setStyleSheet("color: #f44747;")
            self.status.setText("Enter a key or click Skip")
            return

        result = self.license_manager.activate(key)
        if result["success"]:
            self.status.setStyleSheet("color: #4ec9b0;")
            self.status.setText("PRO activated!")
            self.activated.emit(result["license"])
            QTimer.singleShot(600, self.accept)
        else:
            self.status.setStyleSheet("color: #f44747;")
            self.status.setText(result.get("error", "Failed"))

    def _show_help(self):
        QMessageBox.information(
            self,
            "Activation",
            "DXG PRO Edition\n\n"
            "Activation options:\n\n"
            "1. Click 'Skip' for instant access\n"
            "2. Enter any of these keys:\n"
            "   • 1\n"
            "   • 2\n"
            "   • 3\n"
            "   • 4\n"
            "   • DXG-PRO-2026-FOREVER-FULL\n\n"
            "All methods give full PRO access."
        )

    def _show_hardware(self):
        hw_id = self.license_manager.get_hardware_id()
        msg = QMessageBox(self)
        msg.setWindowTitle("Get Personal Key")
        msg.setIcon(QMessageBox.Information)
        msg.setText(
            f"Your Hardware ID:\n\n{hw_id.upper()}\n\n"
            "Send this to Discord miui.1\n"
            "to receive a personal key."
        )
        copy_btn = msg.addButton("Copy", QMessageBox.ActionRole)
        msg.addButton("Close", QMessageBox.RejectRole)
        msg.exec()
        if msg.clickedButton() == copy_btn:
            QApplication.clipboard().setText(hw_id.upper())
