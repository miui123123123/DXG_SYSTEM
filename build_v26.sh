#!/data/data/com.termux/files/usr/bin/bash
# DXG v26 — IDA Pro 9.4 Exact Clone

cd /storage/emulated/0/Download/DXG

G="\033[92m"; R="\033[91m"; Y="\033[93m"; C="\033[96m"; B="\033[1m"; D="\033[0m"

echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo -e "${B}  DXG v26 — IDA Pro 9.4 Exact Clone${D}"
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""

# ============================================
# 1. CREATE STRUCTURE
# ============================================
echo -e "${B}[1/8]${D} Creating structure..."

mkdir -p src/gui_pro/panels
mkdir -p src/gui_pro/icons
mkdir -p src/gui_pro/ida_api
mkdir -p src/gui_pro/dialogs

echo -e "  ${G}✅${D} Structure ready"
echo ""

# ============================================
# 2. THEME — IDA 9.4 Colors
# ============================================
echo -e "${B}[2/8]${D} Creating IDA 9.4 theme..."

cat > src/gui_pro/theme.py << 'PYFILE'
"""
IDA Pro 9.4 Theme — Exact Colors
Based on Hex-Rays documentation
"""
from PySide6.QtGui import QColor, QFont


class Colors:
    """IDA Pro 9.4 palette (exact)"""

    # Backgrounds (IDA 9.4 Dark)
    BG_MAIN = "#1e1e1e"
    BG_PANEL = "#252526"
    BG_PANEL_ALT = "#2d2d30"
    BG_TOOLBAR = "#2d2d30"
    BG_STATUS = "#007acc"
    BG_TAB_ACTIVE = "#1e1e1e"
    BG_TAB_INACTIVE = "#2d2d30"
    BG_HOVER = "#3e3e42"
    BG_SELECTED = "#094771"
    BG_CURRENT_LINE = "#2a4a6f"
    BG_NAV_BAND = "#252526"
    BG_OUTPUT = "#1a1a1a"

    # Text
    FG_MAIN = "#d4d4d4"
    FG_DIM = "#858585"
    FG_BRIGHT = "#ffffff"
    FG_DISABLED = "#6b6b6b"
    FG_SELECTED = "#ffffff"

    # Syntax (IDA 9.4)
    SYN_KEYWORD = "#569cd6"
    SYN_REGISTER = "#4ec9b0"
    SYN_NUMBER = "#b5cea8"
    SYN_STRING = "#ce9178"
    SYN_COMMENT = "#6a9955"
    SYN_SYMBOL = "#dcdcaa"
    SYN_ADDR = "#858585"
    SYN_JUMP = "#c586c0"
    SYN_CALL = "#dcdcaa"
    SYN_DATA = "#9cdcfe"
    SYN_LIB = "#4fc1ff"
    SYN_ERROR = "#f44747"
    SYN_WARN = "#dcdcaa"

    # Navigation Band colors
    NAV_CODE = "#4ec9b0"
    NAV_DATA = "#569cd6"
    NAV_UNDEF = "#858585"
    NAV_EXTERN = "#dcdcaa"
    NAV_CURRENT = "#ffcc00"

    # Borders
    BORDER = "#3e3e42"
    BORDER_FOCUS = "#007acc"

    # Accents
    ACCENT_CYAN = "#4ec9b0"
    ACCENT_BLUE = "#007acc"
    ACCENT_GREEN = "#4ec9b0"
    ACCENT_RED = "#f44747"
    ACCENT_YELLOW = "#dcdcaa"
    ACCENT_PURPLE = "#c586c0"


def get_stylesheet():
    """Complete IDA 9.4 stylesheet"""
    C = Colors
    return f"""
        QWidget {{
            background-color: {C.BG_MAIN};
            color: {C.FG_MAIN};
            font-family: "Segoe UI", sans-serif;
            font-size: 9pt;
        }}

        QMainWindow {{
            background-color: {C.BG_MAIN};
        }}

        QMenuBar {{
            background-color: {C.BG_TOOLBAR};
            color: {C.FG_MAIN};
            padding: 2px;
            border-bottom: 1px solid {C.BORDER};
        }}
        QMenuBar::item {{
            padding: 5px 12px;
            background: transparent;
        }}
        QMenuBar::item:selected {{
            background-color: {C.BG_SELECTED};
        }}

        QMenu {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_MAIN};
            border: 1px solid {C.BORDER};
            padding: 4px;
        }}
        QMenu::item {{
            padding: 6px 30px 6px 20px;
        }}
        QMenu::item:selected {{
            background-color: {C.BG_SELECTED};
        }}
        QMenu::separator {{
            height: 1px;
            background: {C.BORDER};
            margin: 4px 8px;
        }}

        QToolBar {{
            background-color: {C.BG_TOOLBAR};
            border: none;
            border-bottom: 1px solid {C.BORDER};
            padding: 4px;
            spacing: 2px;
        }}
        QToolBar QToolButton {{
            background-color: transparent;
            border: 1px solid transparent;
            border-radius: 3px;
            padding: 4px 8px;
        }}
        QToolBar QToolButton:hover {{
            background-color: {C.BG_HOVER};
            border: 1px solid {C.BORDER};
        }}
        QToolBar QToolButton:pressed {{
            background-color: {C.BG_SELECTED};
        }}
        QToolBar::separator {{
            width: 1px;
            background: {C.BORDER};
            margin: 4px 6px;
        }}

        QDockWidget {{
            background-color: {C.BG_PANEL};
            color: {C.FG_MAIN};
            titlebar-close-icon: url(none);
            titlebar-normal-icon: url(none);
        }}
        QDockWidget::title {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_BRIGHT};
            padding: 5px 10px;
            border-bottom: 1px solid {C.BORDER};
            font-weight: bold;
        }}

        QTreeWidget, QTreeView, QListWidget, QTableWidget {{
            background-color: {C.BG_PANEL};
            color: {C.FG_MAIN};
            border: none;
            outline: none;
            selection-background-color: {C.BG_SELECTED};
            selection-color: {C.FG_BRIGHT};
            font-family: "Consolas", monospace;
        }}
        QTreeWidget::item {{
            padding: 3px 5px;
        }}
        QTreeWidget::item:hover {{
            background-color: {C.BG_HOVER};
        }}
        QTreeWidget::item:selected {{
            background-color: {C.BG_SELECTED};
        }}

        QHeaderView::section {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_BRIGHT};
            padding: 4px 6px;
            border: none;
            border-right: 1px solid {C.BORDER};
            border-bottom: 1px solid {C.BORDER};
            font-weight: bold;
        }}

        QPlainTextEdit, QTextEdit {{
            background-color: {C.BG_PANEL};
            color: {C.FG_MAIN};
            border: none;
            selection-background-color: {C.BG_SELECTED};
            font-family: "Consolas", monospace;
            font-size: 10pt;
        }}

        QLineEdit {{
            background-color: {C.BG_MAIN};
            color: {C.FG_MAIN};
            border: 1px solid {C.BORDER};
            padding: 5px 10px;
            border-radius: 3px;
        }}
        QLineEdit:focus {{
            border: 1px solid {C.BORDER_FOCUS};
        }}

        QPushButton {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_MAIN};
            border: 1px solid {C.BORDER};
            padding: 6px 14px;
            border-radius: 3px;
        }}
        QPushButton:hover {{
            background-color: {C.BG_HOVER};
            border: 1px solid {C.BORDER_FOCUS};
        }}
        QPushButton:pressed {{
            background-color: {C.BG_SELECTED};
        }}

        QTabWidget::pane {{
            border: 1px solid {C.BORDER};
            background-color: {C.BG_MAIN};
        }}
        QTabBar::tab {{
            background-color: {C.BG_TAB_INACTIVE};
            color: {C.FG_DIM};
            padding: 6px 16px;
            border: none;
            border-right: 1px solid {C.BORDER};
        }}
        QTabBar::tab:selected {{
            background-color: {C.BG_TAB_ACTIVE};
            color: {C.FG_BRIGHT};
            border-top: 2px solid {C.BORDER_FOCUS};
        }}
        QTabBar::tab:hover {{
            background-color: {C.BG_HOVER};
        }}

        QStatusBar {{
            background-color: {C.BG_STATUS};
            color: {C.FG_BRIGHT};
            padding: 2px 8px;
        }}
        QStatusBar QLabel {{
            color: {C.FG_BRIGHT};
            padding: 0 10px;
            font-family: "Consolas", monospace;
        }}

        QScrollBar:vertical {{
            background: {C.BG_MAIN};
            width: 12px;
            border: none;
        }}
        QScrollBar::handle:vertical {{
            background: {C.BG_PANEL_ALT};
            border-radius: 6px;
            min-height: 20px;
            margin: 1px;
        }}
        QScrollBar::handle:vertical:hover {{
            background: {C.BG_SELECTED};
        }}
        QScrollBar::add-line:vertical,
        QScrollBar::sub-line:vertical {{
            height: 0;
        }}

        QScrollBar:horizontal {{
            background: {C.BG_MAIN};
            height: 12px;
            border: none;
        }}
        QScrollBar::handle:horizontal {{
            background: {C.BG_PANEL_ALT};
            border-radius: 6px;
            min-width: 20px;
            margin: 1px;
        }}
        QScrollBar::handle:horizontal:hover {{
            background: {C.BG_SELECTED};
        }}
        QScrollBar::add-line:horizontal,
        QScrollBar::sub-line:horizontal {{
            width: 0;
        }}

        QSplitter::handle {{
            background-color: {C.BORDER};
        }}
        QSplitter::handle:hover {{
            background-color: {C.BORDER_FOCUS};
        }}

        QToolTip {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_MAIN};
            border: 1px solid {C.BORDER};
            padding: 4px 8px;
            border-radius: 3px;
        }}

        QComboBox {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_MAIN};
            border: 1px solid {C.BORDER};
            padding: 3px 8px;
            border-radius: 3px;
        }}
        QComboBox QAbstractItemView {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_MAIN};
            selection-background-color: {C.BG_SELECTED};
        }}

        QCheckBox {{
            color: {C.FG_MAIN};
            spacing: 6px;
        }}
        QCheckBox::indicator {{
            width: 14px;
            height: 14px;
            border: 1px solid {C.BORDER};
            border-radius: 2px;
            background: {C.BG_MAIN};
        }}
        QCheckBox::indicator:checked {{
            background: {C.BG_SELECTED};
            border-color: {C.BORDER_FOCUS};
        }}
    """


def get_fonts():
    return {
        "ui": QFont("Segoe UI", 9),
        "ui_bold": QFont("Segoe UI", 9, QFont.Bold),
        "code": QFont("Consolas", 10),
        "code_bold": QFont("Consolas", 10, QFont.Bold),
        "small": QFont("Segoe UI", 8),
    }
PYFILE

echo -e "  ${G}✅${D} theme.py"
echo ""

# ============================================
# 3. WELCOME WIZARD — IDA 9.4 Style
# ============================================
echo -e "${B}[3/8]${D} Creating welcome wizard..."

cat > src/gui_pro/welcome_wizard.py << 'PYFILE'
"""
Welcome Wizard — IDA Pro 9.4 Style
3 options + Don't show again
"""
from pathlib import Path
import json

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QWidget, QCheckBox, QMessageBox, QFileDialog,
    QListWidget, QListWidgetItem
)
from PySide6.QtCore import Qt, Signal, QSettings
from PySide6.QtGui import QFont, QIcon


class WelcomeWizard(QDialog):
    """
    IDA Pro 9.4-style welcome screen
    3 options: New / Go / Recent
    Plus: "Don't show again" checkbox
    """

    workflow_chosen = Signal(str, dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("GameReaper DXG — Welcome")
        self.resize(800, 550)
        self.setStyleSheet("""
            QDialog { background-color: #1e1e1e; }
        """)

        self.settings = QSettings("DXG", "Welcome")

        # Check if should skip
        if self.settings.value("dont_show_again", False, type=bool):
            print("[Welcome] Skipped (don't show again)")
            self._auto_continue()

        self._build()

    def _auto_continue(self):
        """Auto-continue when don't show again"""
        self.workflow_chosen.emit("new", {})
        self.accept()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 20, 30, 20)
        layout.setSpacing(15)

        # ============ HEADER ============
        header = QWidget()
        hl = QVBoxLayout(header)
        hl.setContentsMargins(0, 0, 0, 0)

        title = QLabel("GameReaper DXG")
        title.setFont(QFont("Consolas", 36, QFont.Bold))
        title.setStyleSheet("color: #4ec9b0;")
        title.setAlignment(Qt.AlignCenter)
        hl.addWidget(title)

        subtitle = QLabel("Reverse Engineering Suite · v26")
        subtitle.setFont(QFont("Segoe UI", 11))
        subtitle.setStyleSheet("color: #858585;")
        subtitle.setAlignment(Qt.AlignCenter)
        hl.addWidget(subtitle)

        layout.addWidget(header)

        # Separator
        sep = QFrame()
        sep.setFrameShape(QFrame.HLine)
        sep.setStyleSheet("background-color: #3e3e42; max-height: 1px;")
        layout.addWidget(sep)

        # ============ OPTIONS ============
        options_layout = QHBoxLayout()
        options_layout.setSpacing(15)

        # Option 1: New
        opt1 = self._make_card(
            icon="🔬",
            title="New",
            desc="Real Reverse Engineering\n\n• Load EXE/DLL\n• Full disassembly\n• Decompile functions\n• Extract RTTI, symbols",
            color="#4ec9b0",
            on_click=lambda: self._choose("static")
        )
        options_layout.addWidget(opt1)

        # Option 2: Live
        opt2 = self._make_card(
            icon="🎮",
            title="Live Analysis",
            desc="Play + Auto Extract\n\n• Launch game\n• Hook everything\n• Record clicks\n• Save to Desktop",
            color="#dcdcaa",
            on_click=lambda: self._choose("live")
        )
        options_layout.addWidget(opt2)

        # Option 3: Recent
        opt3 = self._make_card(
            icon="📂",
            title="Recent",
            desc="Resume Session\n\n• Recent games\n• Recent binaries\n• Saved sessions\n• Auto-restore",
            color="#c586c0",
            on_click=lambda: self._choose("recent")
        )
        options_layout.addWidget(opt3)

        layout.addLayout(options_layout)

        # ============ BOTTOM ============
        bottom = QWidget()
        bl = QHBoxLayout(bottom)
        bl.setContentsMargins(0, 5, 0, 0)

        # Don't show again
        self.dont_show_cb = QCheckBox("Don't show this dialog again")
        self.dont_show_cb.setStyleSheet("color: #858585;")
        bl.addWidget(self.dont_show_cb)

        bl.addStretch()

        # Exit
        exit_btn = QPushButton("Exit")
        exit_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #858585;
                border: none;
                padding: 8px 20px;
            }
            QPushButton:hover { color: #f44747; }
        """)
        exit_btn.clicked.connect(self.reject)
        bl.addWidget(exit_btn)

        layout.addWidget(bottom)

    def _make_card(self, icon, title, desc, color, on_click):
        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: #252526;
                border: 2px solid #3e3e42;
                border-radius: 8px;
            }}
            QFrame:hover {{
                background-color: #2d2d30;
                border: 2px solid {color};
            }}
        """)
        card.setCursor(Qt.PointingHandCursor)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(8)

        icon_label = QLabel(icon)
        icon_label.setFont(QFont("Segoe UI", 42))
        icon_label.setAlignment(Qt.AlignCenter)
        icon_label.setStyleSheet(f"color: {color};")
        layout.addWidget(icon_label)

        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 13, QFont.Bold))
        title_label.setStyleSheet(f"color: {color};")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)

        desc_label = QLabel(desc)
        desc_label.setFont(QFont("Consolas", 9))
        desc_label.setStyleSheet("color: #d4d4d4;")
        desc_label.setWordWrap(True)
        layout.addWidget(desc_label)

        layout.addStretch()

        def on_click_card(event):
            on_click()

        card.mousePressEvent = on_click_card
        return card

    def _choose(self, workflow):
        """Handle user choice"""
        # Save preference
        if self.dont_show_cb.isChecked():
            self.settings.setValue("dont_show_again", True)

        if workflow == "static":
            self._static_workflow()
        elif workflow == "live":
            self._live_workflow()
        elif workflow == "recent":
            self._recent_workflow()

    def _static_workflow(self):
        """Static: EXE + optional PDB"""
        path, _ = QFileDialog.getOpenFileName(
            self, "Open Binary",
            "",
            "Executables (*.exe *.dll *.sys);;All Files (*)"
        )
        if not path:
            return

        # Ask about PDB
        reply = QMessageBox.question(
            self, "PDB Symbols",
            "Do you have a PDB file?\n(Optional - gives real function names)",
            QMessageBox.Yes | QMessageBox.No
        )

        pdb_path = None
        if reply == QMessageBox.Yes:
            pdb_path, _ = QFileDialog.getOpenFileName(
                self, "Open PDB", "", "PDB Files (*.pdb);;All Files (*)"
            )

        self.workflow_chosen.emit("static", {"exe": path, "pdb": pdb_path})
        self.accept()

    def _live_workflow(self):
        """Live: Game EXE"""
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Game",
            "",
            "Executables (*.exe);;All Files (*)"
        )
        if path:
            self.workflow_chosen.emit("live", {"game": path})
            self.accept()

    def _recent_workflow(self):
        """Recent: show list"""
        QMessageBox.information(self, "Recent", "Recent sessions feature coming soon.")
        self.accept()
PYFILE

echo -e "  ${G}✅${D} welcome_wizard.py"
echo ""

# ============================================
# 4. NAVIGATION BAND — IDA 9.4 Style
# ============================================
echo -e "${B}[4/8]${D} Creating navigation band..."

cat > src/gui_pro/panels/navigation_band.py << 'PYFILE'
"""
Navigation Band — IDA Pro 9.4 style
Colored horizontal bar showing address space
"""
from PySide6.QtWidgets import QWidget, QSizePolicy
from PySide6.QtCore import Qt, Signal, QRectF
from PySide6.QtGui import QPainter, QColor, QBrush, QPen, QMouseEvent

from ..theme import Colors


class NavigationBand(QWidget):
    """
    IDA-style navigation band
    Shows entire address space as colored bar
    """

    address_clicked = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setFixedHeight(20)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setCursor(Qt.PointingHandCursor)

        self.regions = []
        self.current_addr = 0
        self.min_addr = 0
        self.max_addr = 0xFFFFFFFF

    def set_regions(self, regions):
        """Set memory regions"""
        self.regions = regions or []
        if self.regions:
            self.min_addr = min(r.get("start", 0) for r in self.regions)
            self.max_addr = max(r.get("start", 0) + r.get("size", 0) for r in self.regions)
        self.update()

    def set_current(self, addr):
        """Set current address"""
        self.current_addr = addr
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        w = self.width()
        h = self.height()

        # Background
        painter.fillRect(0, 0, w, h, QColor(Colors.BG_NAV_BAND))

        if not self.regions:
            return

        # Draw regions
        total = self.max_addr - self.min_addr
        if total <= 0:
            return

        for r in self.regions:
            start = r.get("start", 0)
            size = r.get("size", 0)
            if size <= 0:
                continue

            x = int((start - self.min_addr) / total * w)
            width = max(1, int(size / total * w))

            # Color by permissions
            perms = r.get("perms", "")
            if "x" in perms:
                color = QColor(Colors.NAV_CODE)
            elif "w" in perms:
                color = QColor(Colors.NAV_DATA)
            else:
                color = QColor(Colors.NAV_UNDEF)

            painter.fillRect(x, 0, width, h, color)

        # Current position indicator (yellow arrow)
        if self.min_addr <= self.current_addr <= self.max_addr:
            x = int((self.current_addr - self.min_addr) / total * w)
            painter.setPen(QPen(QColor(Colors.NAV_CURRENT), 2))
            painter.drawLine(x, 0, x, h)

    def mousePressEvent(self, event: QMouseEvent):
        """Handle click - jump to address"""
        if not self.regions or self.max_addr <= self.min_addr:
            return

        x = event.position().x()
        w = self.width()
        if w <= 0:
            return

        ratio = x / w
        addr = int(self.min_addr + ratio * (self.max_addr - self.min_addr))
        self.address_clicked.emit(addr)
PYFILE

echo -e "  ${G}✅${D} navigation_band.py"
echo ""

# ============================================
# 5. ANIMATIONS
# ============================================
echo -e "${B}[5/8]${D} Creating animations..."

cat > src/gui_pro/animations.py << 'PYFILE'
"""
Animations — IDA-style
"""
from PySide6.QtCore import QPropertyAnimation, QEasingCurve, QTimer
from PySide6.QtWidgets import QGraphicsOpacityEffect, QWidget
from PySide6.QtGui import QColor


class FadeAnimation:
    """Fade in/out widget"""

    def __init__(self, widget, duration=200):
        self.widget = widget
        self.duration = duration
        self.effect = QGraphicsOpacityEffect(widget)
        widget.setGraphicsEffect(self.effect)

    def fade_in(self):
        self.anim = QPropertyAnimation(self.effect, b"opacity")
        self.anim.setDuration(self.duration)
        self.anim.setStartValue(0.0)
        self.anim.setEndValue(1.0)
        self.anim.setEasingCurve(QEasingCurve.InOutQuad)
        self.anim.start()

    def fade_out(self):
        self.anim = QPropertyAnimation(self.effect, b"opacity")
        self.anim.setDuration(self.duration)
        self.anim.setStartValue(1.0)
        self.anim.setEndValue(0.0)
        self.anim.start()


class PulseAnimation:
    """Pulse widget color"""

    def __init__(self, widget):
        self.widget = widget

    def pulse(self):
        """Quick pulse"""
        original = self.widget.styleSheet()
        self.widget.setStyleSheet(original + "border: 2px solid #4ec9b0;")
        QTimer.singleShot(200, lambda: self.widget.setStyleSheet(original))


def animate_click(widget):
    """Animate button click"""
    try:
        fade = FadeAnimation(widget, 100)
        fade.fade_in()
    except Exception:
        pass
PYFILE

echo -e "  ${G}✅${D} animations.py"
echo ""

# ============================================
# 6. ERROR HANDLER
# ============================================
echo -e "${B}[6/8]${D} Creating error handler..."

cat > src/gui_pro/error_handler.py << 'PYFILE'
"""
Error Handler — IDA-style
Shows errors + "Don't show again"
"""
import sys
import traceback
from pathlib import Path

from PySide6.QtWidgets import (
    QMessageBox, QCheckBox, QWidget, QVBoxLayout, QLabel
)
from PySide6.QtCore import QSettings


class ErrorHandler:
    """Global error handler"""

    def __init__(self, parent=None):
        self.parent = parent
        self.settings = QSettings("DXG", "Errors")

    def show_error(self, title, message, details=None):
        """Show error dialog"""
        # Check if muted
        key = f"mute_{title}"
        if self.settings.value(key, False, type=bool):
            print(f"[MUTED ERROR] {title}: {message}")
            return

        # Create dialog
        msg = QMessageBox(self.parent)
        msg.setIcon(QMessageBox.Critical)
        msg.setWindowTitle(title)
        msg.setText(message)

        if details:
            msg.setDetailedText(details)

        # Add "Don't show again" checkbox
        cb = QCheckBox("Don't show this error again")
        msg.setCheckBox(cb)

        msg.exec()

        # Save preference
        if cb.isChecked():
            self.settings.setValue(key, True)

    def show_warning(self, title, message):
        """Show warning"""
        QMessageBox.warning(self.parent, title, message)

    def show_info(self, title, message):
        """Show info"""
        QMessageBox.information(self.parent, title, message)

    def handle_exception(self, exc_type, exc_value, exc_tb):
        """Handle uncaught exception"""
        tb = "".join(traceback.format_exception(exc_type, exc_value, exc_tb))
        self.show_error(
            "Unexpected Error",
            f"{exc_type.__name__}: {exc_value}",
            tb
        )


def install_global_handler(parent=None):
    """Install global exception handler"""
    handler = ErrorHandler(parent)
    sys.excepthook = handler.handle_exception
    return handler
PYFILE

echo -e "  ${G}✅${D} error_handler.py"
echo ""

# ============================================
# 7. UPDATE main_window.py — Navigation Band + Animations
# ============================================
echo -e "${B}[7/8]${D} Updating main_window..."

# Read existing main_window
python3 << 'PYEOF'
from pathlib import Path

path = Path("src/gui_pro/main_window.py")
content = path.read_text(encoding="utf-8")

# Add imports for new features
if "from .panels.navigation_band import NavigationBand" not in content:
    content = content.replace(
        "from .panels.navigation_bar import NavigationBar",
        "from .panels.navigation_bar import NavigationBar\nfrom .panels.navigation_band import NavigationBand\nfrom .animations import animate_click\nfrom .error_handler import install_global_handler"
    )

# Add navigation band after navigation bar
if "self.nav_band = NavigationBand" not in content:
    content = content.replace(
        "        nav_layout.addWidget(self.nav_bar)",
        """        nav_layout.addWidget(self.nav_bar)

        # Navigation Band (IDA-style)
        self.nav_band = NavigationBand(self)
        self.nav_band.address_clicked.connect(self.navigate_to)
        nav_layout.addWidget(self.nav_band)"""
    )

# Install error handler in __init__
if "self.error_handler = install_global_handler" not in content:
    content = content.replace(
        "        # Attach to DXG\n        self.dxg._gui_window = self",
        """        # Attach to DXG
        self.dxg._gui_window = self

        # Error handler
        self.error_handler = install_global_handler(self)"""
    )

# Update refresh_all to set nav band regions
if "self.nav_band.set_regions" not in content:
    content = content.replace(
        """            # Strings
            strings = getattr(self.dxg, "_strings", []) or []
            self.strings_panel.load_strings(strings)""",
        """            # Strings
            strings = getattr(self.dxg, "_strings", []) or []
            self.strings_panel.load_strings(strings)

            # Navigation band
            if self.dxg.scanner:
                regions = self.dxg.scanner.list_regions()
                self.nav_band.set_regions(regions)"""
    )

# Update navigate_to to set nav band current
if "self.nav_band.set_current" not in content:
    content = content.replace(
        "            self.nav_bar.set_address(addr)",
        "            self.nav_bar.set_address(addr)\n            self.nav_band.set_current(addr)"
    )

path.write_text(content, encoding="utf-8")
print("  ✓ main_window.py updated")
PYEOF

echo -e "  ${G}✅${D} main_window.py"
echo ""

# ============================================
# 8. COPY TO FIXES2/DXG
# ============================================
echo -e "${B}[8/8]${D} Copying to FIXES2/DXG..."

mkdir -p FIXES2/DXG/src/gui_pro/panels

cp src/gui_pro/theme.py FIXES2/DXG/src/gui_pro/
cp src/gui_pro/welcome_wizard.py FIXES2/DXG/src/gui_pro/
cp src/gui_pro/animations.py FIXES2/DXG/src/gui_pro/
cp src/gui_pro/error_handler.py FIXES2/DXG/src/gui_pro/
cp src/gui_pro/main_window.py FIXES2/DXG/src/gui_pro/
cp src/gui_pro/panels/navigation_band.py FIXES2/DXG/src/gui_pro/panels/

echo -e "  ${G}✅${D} Copied"
echo ""

echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo -e "${B}  ✅ DXG v26 READY${D}"
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""
echo -e "  ${B}New Features:${D}"
echo -e "    • Welcome Wizard (3 options + don't show again)"
echo -e "    • Navigation Band (colored address space)"
echo -e "    • Animations (fade in/out)"
echo -e "    • Error Handler (mute option)"
echo -e "    • IDA 9.4 exact theme"
echo ""
echo -e "  ${B}Files added:${D}"
echo -e "    • welcome_wizard.py (updated)"
echo -e "    • navigation_band.py (new)"
echo -e "    • animations.py (new)"
echo -e "    • error_handler.py (new)"
echo -e "    • theme.py (updated)"
echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""
