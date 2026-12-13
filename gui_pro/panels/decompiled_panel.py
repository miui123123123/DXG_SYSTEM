"""
Decompiled C Panel
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPlainTextEdit
from PySide6.QtGui import QFont, QSyntaxHighlighter, QTextCharFormat, QColor
from PySide6.QtCore import QRegularExpression


class CHighlighter(QSyntaxHighlighter):
    """C code highlighter"""

    KEYWORDS = {
        "if", "else", "while", "for", "return", "break", "continue",
        "switch", "case", "default", "goto", "do", "sizeof", "typedef",
        "struct", "union", "enum", "static", "const", "volatile",
        "extern", "register", "inline"
    }
    TYPES = {
        "int", "char", "void", "float", "double", "long", "short",
        "unsigned", "signed", "uint8_t", "uint16_t", "uint32_t", "uint64_t",
        "int8_t", "int16_t", "int32_t", "int64_t", "size_t", "bool",
        "BOOL", "DWORD", "WORD", "BYTE", "HANDLE", "LPVOID"
    }

    def __init__(self, document):
        super().__init__(document)
        self._rules = []

        # Comments
        self._add(r"//[^\n]*", "#6a9955")
        self._add(r"/\*[\s\S]*?\*/", "#6a9955")

        # Numbers
        self._add(r"\b0x[0-9a-fA-F]+\b", "#b5cea8")
        self._add(r"\b\d+\b", "#b5cea8")

        # Strings
        self._add(r'"[^"]*"', "#ce9178")

        # Types
        type_pat = r"\b(" + "|".join(self.TYPES) + r")\b"
        self._add(type_pat, "#4ec9b0")

        # Keywords
        kw_pat = r"\b(" + "|".join(self.KEYWORDS) + r")\b"
        self._add(kw_pat, "#569cd6")

        # Function calls
        self._add(r"\b[a-zA-Z_]\w*(?=\s*\()", "#dcdcaa")

    def _add(self, pattern, color):
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))
        regex = QRegularExpression(pattern, QRegularExpression.CaseInsensitiveOption)
        self._rules.append((regex, fmt))

    def highlightBlock(self, text):
        for regex, fmt in self._rules:
            it = regex.globalMatch(text)
            while it.hasNext():
                m = it.next()
                self.setFormat(m.capturedStart(), m.capturedLength(), fmt)


class DecompiledPanel(QWidget):
    """Decompiled C code"""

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

        title = QLabel("📖 Decompiled (C)")
        title.setStyleSheet("color: #4ec9b0; font-weight: bold;")
        tl.addWidget(title)
        tl.addStretch()

        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color: #858585; font-size: 9pt;")
        tl.addWidget(self.status_label)

        layout.addWidget(title_bar)

        # Text
        self.text = QPlainTextEdit()
        self.text.setReadOnly(True)
        self.text.setFont(QFont("Consolas", 10))
        self.text.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.text.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: none;
                padding: 8px;
                selection-background-color: #094771;
            }
        """)

        self.highlighter = CHighlighter(self.text.document())

        layout.addWidget(self.text)

    def set_code(self, code, status=""):
        """Set decompiled code"""
        self.text.setPlainText(code)
        self.status_label.setText(status)

    def clear(self):
        self.text.clear()
        self.status_label.setText("")
