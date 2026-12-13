"""
Error Handler - Global exception handler for DXG
"""
import sys
import traceback


class ErrorHandler:
    def __init__(self, parent=None):
        self.parent = parent
        try:
            from PySide6.QtCore import QSettings
            self.settings = QSettings("DXG", "Errors")
        except Exception:
            self.settings = None

    def show_error(self, title, message, details=None):
        try:
            from PySide6.QtWidgets import QMessageBox, QCheckBox
            msg = QMessageBox(self.parent)
            msg.setIcon(QMessageBox.Critical)
            msg.setWindowTitle(title)
            msg.setText(message)
            if details:
                msg.setDetailedText(details)
            cb = QCheckBox("Don't show again")
            msg.setCheckBox(cb)
            msg.exec()
        except Exception:
            print(f"[ERROR] {title}: {message}")
            if details:
                print(details)

    def show_warning(self, title, message):
        try:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.warning(self.parent, title, message)
        except Exception:
            print(f"[WARN] {title}: {message}")

    def show_info(self, title, message):
        try:
            from PySide6.QtWidgets import QMessageBox
            QMessageBox.information(self.parent, title, message)
        except Exception:
            print(f"[INFO] {title}: {message}")

    def handle_exception(self, exc_type, exc_value, exc_tb):
        tb = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        print(f"[UNCAUGHT] {tb}")
        self.show_error("Unexpected Error",
                        f"{exc_type.__name__}: {exc_value}", tb)


def install_global_handler(parent=None):
    """Install global exception handler"""
    handler = ErrorHandler(parent)
    sys.excepthook = handler.handle_exception
    return handler
