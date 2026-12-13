"""
Welcome Wizard - First screen with 2 options
"""
import os
from pathlib import Path

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QWidget, QSizePolicy, QGraphicsDropShadowEffect
)
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import (
    QFont, QColor, QPalette, QLinearGradient, QBrush, QPainter,
    QPixmap, QIcon
)


class WelcomeWizard(QDialog):
    """
    Welcome screen with 2 big options:
    1. 🔬 Real Reverse Engineering (Static)
    2. 🎮 Live Analysis (Play + Extract)
    """

    workflow_chosen = Signal(str, dict)  # ("static" or "live", extra_data)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("GameReaper DXG — Welcome")
        self.resize(900, 600)
        self.setStyleSheet("""
            QDialog {
                background-color: #1e1e1e;
            }
        """)

        # Remove title bar for full custom look
        self.setWindowFlag(Qt.WindowType.FramelessWindowHint, False)

        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 30, 40, 30)
        layout.setSpacing(20)

        # ============ HEADER ============
        header = QWidget()
        header_layout = QVBoxLayout(header)
        header_layout.setContentsMargins(0, 0, 0, 0)
        header_layout.setSpacing(5)

        # Logo
        logo = QLabel("DXG")
        logo.setFont(QFont("Consolas", 42, QFont.Bold))
        logo.setStyleSheet("color: #4ec9b0;")
        logo.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(logo)

        # Subtitle
        subtitle = QLabel("GameReaper v23 · Deep Understanding Engine")
        subtitle.setFont(QFont("Segoe UI", 12))
        subtitle.setStyleSheet("color: #858585;")
        subtitle.setAlignment(Qt.AlignCenter)
        header_layout.addWidget(subtitle)

        layout.addWidget(header)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("background-color: #3e3e42; max-height: 1px;")
        layout.addWidget(sep)

        # ============ QUESTION ============
        question = QLabel("What do you want to do?")
        question.setFont(QFont("Segoe UI", 16, QFont.Bold))
        question.setStyleSheet("color: #ffffff; padding: 10px;")
        question.setAlignment(Qt.AlignCenter)
        layout.addWidget(question)

        # ============ OPTIONS ============
        options_layout = QHBoxLayout()
        options_layout.setSpacing(20)

        # Option 1: Static (Real RE)
        opt1 = self._make_option(
            icon="🔬",
            title="Real Reverse Engineering",
            subtitle="Static Analysis",
            description=(
                "Open a binary and analyze it statically.\n\n"
                "• Load EXE / DLL\n"
                "• Disassemble everything\n"
                "• Decompile functions\n"
                "• Extract RTTI, symbols, strings\n"
                "• Generate source code\n\n"
                "Perfect for: Understanding a binary\n"
                "without running it."
            ),
            color="#4ec9b0",
            on_click=lambda: self._choose("static")
        )
        options_layout.addWidget(opt1)

        # Option 2: Live (Play + Extract)
        opt2 = self._make_option(
            icon="🎮",
            title="Live Analysis",
            subtitle="Play the Game",
            description=(
                "Launch a game and analyze it LIVE.\n\n"
                "• Launch the game\n"
                "• Hook every function\n"
                "• Record all clicks\n"
                "• Capture function calls\n"
                "• Build source from behavior\n"
                "• Save everything to Desktop\n\n"
                "Perfect for: Understanding a game\n"
                "while playing it."
            ),
            color="#dcdcaa",
            on_click=lambda: self._choose("live")
        )
        options_layout.addWidget(opt2)

        layout.addLayout(options_layout)

        # ============ BOTTOM ============
        bottom = QHBoxLayout()
        bottom.addStretch()

        exit_btn = QPushButton("Exit")
        exit_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #858585;
                border: none;
                padding: 8px 20px;
                font-size: 10pt;
            }
            QPushButton:hover {
                color: #f44747;
            }
        """)
        exit_btn.clicked.connect(self.reject)
        bottom.addWidget(exit_btn)

        layout.addLayout(bottom)

    def _make_option(self, icon, title, subtitle, description, color, on_click):
        """Create clickable option card"""
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #252526;
                border: 2px solid #3e3e42;
                border-radius: 10px;
            }}
            QFrame:hover {{
                background-color: #2d2d30;
                border: 2px solid {color};
            }}
        """)
        card.setCursor(Qt.PointingHandCursor)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(10)

        # Icon
        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI", 48))
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet(f"color: {color};")
        layout.addWidget(icon_label)

        # Title
        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title_label.setStyleSheet(f"color: {color};")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        # Subtitle
        sub_label = QLabel(subtitle)
        sub_label.setFont(QFont("Segoe UI", 10))
        sub_label.setStyleSheet("color: #858585;")
        sub_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(sub_label)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("background-color: #3e3e42; max-height: 1px; margin: 10px 0;")
        layout.addWidget(sep)

        # Description
        desc_label = QLabel(description)
        desc_label.setFont(QFont("Consolas", 9))
        desc_label.setStyleSheet("color: #d4d4d4; line-height: 1.5;")
        desc_label.setWordWrap(True)
        desc_label.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        layout.addWidget(desc_label)

        layout.addStretch()

        # Click handler
        def on_click_card(event):
            on_click()

        card.mousePressEvent = on_click_card
        return card

    def _choose(self, workflow):
        """User chose a workflow"""
        if workflow == "static":
            self._static_workflow()
        elif workflow == "live":
            self._live_workflow()

    def _static_workflow(self):
        """Static: ask for EXE + optional PDB"""
        from PySide6.QtWidgets import QFileDialog, QMessageBox

        path, _ = QFileDialog.getOpenFileName(
            self, "Select Binary to Analyze",
            "",
            "Executables (*.exe *.dll *.sys *.bin);;All Files (*)"
        )
        if not path:
            return

        # Ask about PDB
        has_pdb = QMessageBox.question(
            self, "PDB Symbols",
            "Do you have a PDB file with symbols?\n\n"
            "(Optional — provides real function names)",
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )

        pdb_path = None
        if has_pdb == QMessageBox.Yes:
            pdb_path, _ = QFileDialog.getOpenFileName(
                self, "Select PDB File",
                "",
                "PDB Files (*.pdb);;All Files (*)"
            )

        self.workflow_chosen.emit("static", {
            "exe": path,
            "pdb": pdb_path,
        })
        self.accept()

    def _live_workflow(self):
        """Live: ask for game EXE"""
        from PySide6.QtWidgets import QFileDialog

        path, _ = QFileDialog.getOpenFileName(
            self, "Select Game to Play",
            "",
            "Executables (*.exe);;All Files (*)"
        )
        if not path:
            return

        self.workflow_chosen.emit("live", {
            "game": path,
        })
        self.accept()
