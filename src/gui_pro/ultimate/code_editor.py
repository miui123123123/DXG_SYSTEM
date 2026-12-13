"""
Embedded Code Editor — replaces VS Code
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPlainTextEdit,
    QPushButton, QLabel, QComboBox, QFileDialog, QMessageBox,
    QTabWidget
)
from PySide6.QtGui import (
    QFont, QSyntaxHighlighter, QTextCharFormat, QColor,
    QKeySequence, QShortcut, QTextCursor
)
from PySide6.QtCore import Qt, QRegularExpression, Signal


class PythonHighlighter(QSyntaxHighlighter):
    """Python syntax highlighter"""

    def __init__(self, document):
        super().__init__(document)
        self._rules = []

        # Keywords
        self._add(r"\b(def|class|return|if|elif|else|for|while|try|except|finally|with|as|import|from|pass|break|continue|yield|lambda|and|or|not|in|is|None|True|False|self|print)\b",
                  "#569cd6", bold=True)

        # Strings
        self._add(r'"[^"\\]*(\\.[^"\\]*)*"', "#ce9178")
        self._add(r"'[^'\\]*(\\.[^'\\]*)*'", "#ce9178")

        # Numbers
        self._add(r"\b0x[0-9a-fA-F]+\b", "#b5cea8")
        self._add(r"\b\d+\b", "#b5cea8")

        # Comments
        self._add(r"#[^\n]*", "#6a9955", italic=True)

        # IDA APIs
        self._add(r"\b(idc|idaapi|idautils|ida_bytes|ida_funcs|ida_name|ida_kernwin|ida_lines|ida_segment|ida_ida|ida_idaapi)\b",
                  "#4ec9b0", bold=True)

        # DXG APIs
        self._add(r"\b(dxg|window|scanner)\b", "#dcdcaa", bold=True)

    def _add(self, pattern, color, bold=False, italic=False):
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))
        if bold:
            fmt.setFontWeight(QFont.Bold)
        if italic:
            fmt.setFontItalic(True)
        self._rules.append((QRegularExpression(pattern), fmt))

    def highlightBlock(self, text):
        for regex, fmt in self._rules:
            it = regex.globalMatch(text)
            while it.hasNext():
                m = it.next()
                self.setFormat(m.capturedStart(), m.capturedLength(), fmt)


class EmbeddedEditor(QWidget):
    """
    Embedded Python/C editor
    Replaces need for VS Code
    """

    code_saved = Signal(str, str)  # path, content

    def __init__(self, parent_window=None):
        super().__init__(parent_window)
        self.window = parent_window
        self.current_file = None

        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ============ TOOLBAR ============
        toolbar = QWidget()
        toolbar.setStyleSheet("background-color: #2d2d30; border-bottom: 1px solid #3e3e42;")
        toolbar.setFixedHeight(36)

        tl = QHBoxLayout(toolbar)
        tl.setContentsMargins(8, 4, 8, 4)
        tl.setSpacing(4)

        # Language selector
        lang = QLabel("Language:")
        lang.setStyleSheet("color: #858585;")
        tl.addWidget(lang)

        self.lang_combo = QComboBox()
        self.lang_combo.addItems(["Python", "C", "C++", "JavaScript", "Assembly"])
        self.lang_combo.currentTextChanged.connect(self._on_lang_change)
        tl.addWidget(self.lang_combo)

        tl.addStretch()

        # Buttons
        new_btn = QPushButton("New")
        new_btn.clicked.connect(self.new_file)
        tl.addWidget(new_btn)

        open_btn = QPushButton("Open")
        open_btn.clicked.connect(self.open_file)
        tl.addWidget(open_btn)

        save_btn = QPushButton("Save")
        save_btn.setStyleSheet("background-color: #0e7a0e; color: white;")
        save_btn.clicked.connect(self.save_file)
        tl.addWidget(save_btn)

        run_btn = QPushButton("Run")
        run_btn.setStyleSheet("background-color: #0e639c; color: white;")
        run_btn.clicked.connect(self.run_code)
        tl.addWidget(run_btn)

        layout.addWidget(toolbar)

        # ============ LINE NUMBERS + EDITOR ============
        editor_container = QWidget()
        el = QHBoxLayout(editor_container)
        el.setContentsMargins(0, 0, 0, 0)
        el.setSpacing(0)

        # Editor
        self.editor = QPlainTextEdit()
        self.editor.setFont(QFont("Consolas", 11))
        self.editor.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: none;
                padding: 10px;
                selection-background-color: #094771;
            }
        """)
        self.editor.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.editor.setTabStopDistance(40)

        self.highlighter = PythonHighlighter(self.editor.document())

        el.addWidget(self.editor)
        layout.addWidget(editor_container)

        # ============ STATUS ============
        self.status = QLabel("Ready — Ctrl+S to save, F5 to run")
        self.status.setStyleSheet("""
            background-color: #2d2d30;
            color: #858585;
            padding: 5px;
            font-size: 9pt;
        """)
        self.status.setFixedHeight(24)
        layout.addWidget(self.status)

        # Shortcuts
        QShortcut(QKeySequence("Ctrl+S"), self, self.save_file)
        QShortcut(QKeySequence("Ctrl+N"), self, self.new_file)
        QShortcut(QKeySequence("Ctrl+O"), self, self.open_file)
        QShortcut(QKeySequence("F5"), self, self.run_code)

    def _on_lang_change(self, lang):
        """Change highlighter"""
        if lang == "Python":
            self.highlighter = PythonHighlighter(self.editor.document())
        else:
            self.highlighter = PythonHighlighter(self.editor.document())

    def new_file(self):
        self.editor.clear()
        self.current_file = None
        self.status.setText("New file")

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open File", "",
            "Python (*.py);;C/C++ (*.c *.cpp *.h *.hpp);;All (*.*)"
        )
        if path:
            try:
                from pathlib import Path
                self.editor.setPlainText(Path(path).read_text(encoding="utf-8", errors="ignore"))
                self.current_file = path
                self.status.setText(f"Opened: {path}")
            except Exception as e:
                QMessageBox.critical(self, "Error", str(e))

    def save_file(self):
        if not self.current_file:
            path, _ = QFileDialog.getSaveFileName(
                self, "Save As", "script.py",
                "Python (*.py);;All (*.*)"
            )
            if not path:
                return
            self.current_file = path

        try:
            from pathlib import Path
            content = self.editor.toPlainText()
            Path(self.current_file).write_text(content, encoding="utf-8")
            self.status.setText(f"Saved: {self.current_file}")
            self.code_saved.emit(self.current_file, content)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def run_code(self):
        """Run current code"""
        code = self.editor.toPlainText()
        if not code.strip():
            return

        if self.window and hasattr(self.window, "on_embedded_run"):
            self.window.on_embedded_run(code)
        else:
            self.status.setText("Cannot run — window not connected")

    def load_code(self, code, filename=None):
        """Load code into editor"""
        self.editor.setPlainText(code)
        self.current_file = filename
        if filename:
            self.status.setText(f"Loaded: {filename}")
