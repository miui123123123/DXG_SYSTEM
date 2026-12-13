"""
IDA Pro 8.x Theme — Exact colors
"""
from PySide6.QtGui import QColor, QFont


class Colors:
    """IDA Pro 8.x palette (exact)"""

    # Backgrounds
    BG_MAIN = "#1e1e1e"
    BG_PANEL = "#252526"
    BG_PANEL_ALT = "#2d2d30"
    BG_TOOLBAR = "#333333"
    BG_STATUS = "#007acc"
    BG_TAB_ACTIVE = "#1e1e1e"
    BG_TAB_INACTIVE = "#2d2d30"
    BG_HOVER = "#3e3e42"
    BG_SELECTED = "#094771"
    BG_CURRENT_LINE = "#2a4a6f"
    BG_OUTPUT = "#1a1a1a"
    BG_NAV_BAR = "#252526"

    # Text
    FG_MAIN = "#d4d4d4"
    FG_DIM = "#858585"
    FG_BRIGHT = "#ffffff"
    FG_DISABLED = "#6b6b6b"
    FG_SELECTED = "#ffffff"

    # Syntax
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
    SYN_HEX_ZERO = "#404040"
    SYN_HEX_TEXT = "#4ec9b0"
    SYN_HEX_HIGH = "#f44747"

    # Borders
    BORDER = "#3e3e42"
    BORDER_FOCUS = "#007acc"
    BORDER_DARK = "#1e1e1e"

    # Accents
    ACCENT_CYAN = "#4ec9b0"
    ACCENT_BLUE = "#007acc"
    ACCENT_GREEN = "#4ec9b0"
    ACCENT_RED = "#f44747"
    ACCENT_YELLOW = "#dcdcaa"
    ACCENT_PURPLE = "#c586c0"
    ACCENT_ORANGE = "#ce9178"


def get_stylesheet():
    """Complete IDA Pro-style stylesheet"""
    C = Colors
    return f"""
        /* ============ BASE ============ */
        QWidget {{
            background-color: {C.BG_MAIN};
            color: {C.FG_MAIN};
            font-family: "Segoe UI", "Consolas", sans-serif;
            font-size: 9pt;
        }}

        QMainWindow {{
            background-color: {C.BG_MAIN};
        }}

        /* ============ MENU BAR ============ */
        QMenuBar {{
            background-color: {C.BG_TOOLBAR};
            color: {C.FG_MAIN};
            padding: 2px;
            border-bottom: 1px solid {C.BORDER};
            font-size: 9pt;
        }}
        QMenuBar::item {{
            padding: 5px 10px;
            background: transparent;
            border-radius: 3px;
        }}
        QMenuBar::item:selected {{
            background-color: {C.BG_SELECTED};
        }}
        QMenuBar::item:pressed {{
            background-color: {C.BG_SELECTED};
        }}

        QMenu {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_MAIN};
            border: 1px solid {C.BORDER};
            padding: 4px;
            font-size: 9pt;
        }}
        QMenu::item {{
            padding: 6px 30px 6px 28px;
            border-radius: 3px;
        }}
        QMenu::item:selected {{
            background-color: {C.BG_SELECTED};
        }}
        QMenu::item:disabled {{
            color: {C.FG_DISABLED};
        }}
        QMenu::separator {{
            height: 1px;
            background: {C.BORDER};
            margin: 4px 8px;
        }}
        QMenu::icon {{
            padding-left: 8px;
        }}

        /* ============ TOOLBAR ============ */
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
            color: {C.FG_MAIN};
            font-size: 9pt;
        }}
        QToolBar QToolButton:hover {{
            background-color: {C.BG_HOVER};
            border: 1px solid {C.BORDER};
        }}
        QToolBar QToolButton:pressed {{
            background-color: {C.BG_SELECTED};
        }}
        QToolBar QToolButton:checked {{
            background-color: {C.BG_SELECTED};
            border: 1px solid {C.BORDER_FOCUS};
        }}
        QToolBar::separator {{
            width: 1px;
            background: {C.BORDER};
            margin: 4px 6px;
        }}

        /* ============ NAVIGATION BAR ============ */
        QWidget#NavBar {{
            background-color: {C.BG_NAV_BAR};
            border-bottom: 1px solid {C.BORDER};
        }}

        /* ============ DOCK WIDGETS ============ */
        QDockWidget {{
            background-color: {C.BG_PANEL};
            color: {C.FG_MAIN};
            titlebar-close-icon: url(none);
            titlebar-normal-icon: url(none);
            font-size: 9pt;
        }}
        QDockWidget::title {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_BRIGHT};
            padding: 5px 10px;
            border-bottom: 1px solid {C.BORDER};
            text-align: left;
            font-weight: bold;
            font-size: 9pt;
        }}
        QDockWidget::close-button,
        QDockWidget::float-button {{
            background: {C.BG_PANEL_ALT};
            border: none;
            padding: 2px;
        }}
        QDockWidget::close-button:hover,
        QDockWidget::float-button:hover {{
            background: {C.BG_HOVER};
        }}

        /* ============ TREE / LIST ============ */
        QTreeWidget, QTreeView, QListWidget, QTableWidget {{
            background-color: {C.BG_PANEL};
            color: {C.FG_MAIN};
            border: none;
            outline: none;
            alternate-background-color: {C.BG_PANEL_ALT};
            selection-background-color: {C.BG_SELECTED};
            selection-color: {C.FG_BRIGHT};
            font-family: "Consolas", monospace;
            font-size: 9pt;
        }}
        QTreeWidget::item, QListWidget::item {{
            padding: 3px 5px;
            border: none;
        }}
        QTreeWidget::item:hover, QListWidget::item:hover {{
            background-color: {C.BG_HOVER};
        }}
        QTreeWidget::item:selected, QListWidget::item:selected {{
            background-color: {C.BG_SELECTED};
            color: {C.FG_BRIGHT};
        }}
        QTreeWidget::branch {{
            background: transparent;
        }}

        /* ============ HEADERS ============ */
        QHeaderView::section {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_BRIGHT};
            padding: 4px 6px;
            border: none;
            border-right: 1px solid {C.BORDER};
            border-bottom: 1px solid {C.BORDER};
            font-size: 9pt;
            font-weight: bold;
        }}
        QHeaderView::section:hover {{
            background-color: {C.BG_HOVER};
        }}

        /* ============ TEXT EDITORS ============ */
        QPlainTextEdit, QTextEdit {{
            background-color: {C.BG_PANEL};
            color: {C.FG_MAIN};
            border: none;
            selection-background-color: {C.BG_SELECTED};
            selection-color: {C.FG_BRIGHT};
            padding: 4px;
            font-family: "Consolas", monospace;
            font-size: 10pt;
        }}

        /* ============ LINE EDIT ============ */
        QLineEdit {{
            background-color: {C.BG_MAIN};
            color: {C.FG_MAIN};
            border: 1px solid {C.BORDER};
            padding: 5px 10px;
            border-radius: 3px;
            font-size: 9pt;
        }}
        QLineEdit:focus {{
            border: 1px solid {C.BORDER_FOCUS};
            background-color: {C.BG_PANEL};
        }}

        /* ============ BUTTONS ============ */
        QPushButton {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_MAIN};
            border: 1px solid {C.BORDER};
            padding: 6px 14px;
            border-radius: 3px;
            font-size: 9pt;
        }}
        QPushButton:hover {{
            background-color: {C.BG_HOVER};
            border: 1px solid {C.BORDER_FOCUS};
        }}
        QPushButton:pressed {{
            background-color: {C.BG_SELECTED};
        }}
        QPushButton:disabled {{
            color: {C.FG_DISABLED};
        }}

        /* ============ TABS ============ */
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
            font-size: 9pt;
        }}
        QTabBar::tab:selected {{
            background-color: {C.BG_TAB_ACTIVE};
            color: {C.FG_BRIGHT};
            border-top: 2px solid {C.BORDER_FOCUS};
        }}
        QTabBar::tab:hover {{
            background-color: {C.BG_HOVER};
        }}

        /* ============ STATUS BAR ============ */
        QStatusBar {{
            background-color: {C.BG_STATUS};
            color: {C.FG_BRIGHT};
            padding: 2px 8px;
            font-size: 9pt;
        }}
        QStatusBar::item {{
            border: none;
        }}
        QStatusBar QLabel {{
            color: {C.FG_BRIGHT};
            padding: 0 10px;
            font-family: "Consolas", monospace;
        }}

        /* ============ SCROLLBARS ============ */
        QScrollBar:vertical {{
            background: {C.BG_MAIN};
            width: 12px;
            border: none;
            margin: 0;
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
        QScrollBar::add-page:vertical,
        QScrollBar::sub-page:vertical {{
            background: transparent;
        }}

        QScrollBar:horizontal {{
            background: {C.BG_MAIN};
            height: 12px;
            border: none;
            margin: 0;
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

        /* ============ SPLITTER ============ */
        QSplitter::handle {{
            background-color: {C.BORDER};
        }}
        QSplitter::handle:hover {{
            background-color: {C.BORDER_FOCUS};
        }}
        QSplitter::handle:horizontal {{
            width: 3px;
        }}
        QSplitter::handle:vertical {{
            height: 3px;
        }}

        /* ============ TOOLTIP ============ */
        QToolTip {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_MAIN};
            border: 1px solid {C.BORDER};
            padding: 4px 8px;
            border-radius: 3px;
            font-size: 9pt;
        }}

        /* ============ COMBO BOX ============ */
        QComboBox {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_MAIN};
            border: 1px solid {C.BORDER};
            padding: 3px 8px;
            border-radius: 3px;
            font-size: 9pt;
        }}
        QComboBox:hover {{
            border-color: {C.BORDER_FOCUS};
        }}
        QComboBox::drop-down {{
            border: none;
            width: 18px;
        }}
        QComboBox QAbstractItemView {{
            background-color: {C.BG_PANEL_ALT};
            color: {C.FG_MAIN};
            selection-background-color: {C.BG_SELECTED};
            border: 1px solid {C.BORDER};
        }}

        /* ============ CHECKBOX ============ */
        QCheckBox {{
            color: {C.FG_MAIN};
            spacing: 6px;
            font-size: 9pt;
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

        /* ============ PROGRESS BAR ============ */
        QProgressBar {{
            background-color: {C.BG_MAIN};
            border: 1px solid {C.BORDER};
            border-radius: 3px;
            text-align: center;
            color: {C.FG_BRIGHT};
            font-size: 9pt;
        }}
        QProgressBar::chunk {{
            background-color: {C.BG_STATUS};
            border-radius: 2px;
        }}

        /* ============ SPLASH SCREEN ============ */
        QSplashScreen {{
            background-color: {C.BG_MAIN};
            color: {C.FG_MAIN};
        }}
    """


def get_fonts():
    """Standard fonts"""
    return {
        "ui": QFont("Segoe UI", 9),
        "ui_bold": QFont("Segoe UI", 9, QFont.Bold),
        "ui_large": QFont("Segoe UI", 11, QFont.Bold),
        "code": QFont("Consolas", 10),
        "code_bold": QFont("Consolas", 10, QFont.Bold),
        "code_small": QFont("Consolas", 9),
        "small": QFont("Segoe UI", 8),
    }
