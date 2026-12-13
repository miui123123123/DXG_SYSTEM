"""
Splash Screen - IDA Pro style
"""
from PySide6.QtWidgets import QSplashScreen, QLabel, QVBoxLayout, QWidget
from PySide6.QtGui import QPixmap, QPainter, QColor, QFont, QLinearGradient, QBrush
from PySide6.QtCore import Qt, QTimer


class DXGSplash(QSplashScreen):
    """Custom splash screen"""

    def __init__(self):
        # Create pixmap
        pixmap = QPixmap(500, 320)
        pixmap.fill(QColor("#1e1e1e"))

        # Draw gradient
        painter = QPainter(pixmap)
        gradient = QLinearGradient(0, 0, 500, 320)
        gradient.setColorAt(0, QColor("#1e1e1e"))
        gradient.setColorAt(1, QColor("#0d3a5c"))
        painter.fillRect(0, 0, 500, 320, QBrush(gradient))

        # Draw "DXG" logo
        painter.setPen(QColor("#4ec9b0"))
        font = QFont("Consolas", 48, QFont.Bold)
        painter.setFont(font)
        painter.drawText(0, 0, 500, 200, Qt.AlignCenter, "DXG")

        # Subtitle
        painter.setPen(QColor("#d4d4d4"))
        font = QFont("Segoe UI", 14)
        painter.setFont(font)
        painter.drawText(0, 150, 500, 100, Qt.AlignCenter,
                         "GameReaper v21 · IDA Pro Style")

        # Footer
        painter.setPen(QColor("#858585"))
        font = QFont("Segoe UI", 9)
        painter.setFont(font)
        painter.drawText(0, 250, 500, 60, Qt.AlignCenter,
                         "Loading extensions...")

        painter.end()

        super().__init__(pixmap)
        self.setWindowFlag(Qt.WindowStaysOnTopHint)

    def show_message(self, msg):
        """Update message"""
        self.showMessage(
            msg,
            Qt.AlignBottom | Qt.AlignHCenter,
            QColor("#d4d4d4")
        )
