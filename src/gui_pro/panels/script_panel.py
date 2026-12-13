"""
Script Panel - IDA Pro style script editor
"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPlainTextEdit, QPushButton,
    QComboBox, QLabel, QSplitter, QListWidget, QListWidgetItem
)
from PySide6.QtGui import (
    QFont, QSyntaxHighlighter, QTextCharFormat, QColor,
    QTextCursor, QKeySequence, QShortcut
)
from PySide6.QtCore import Qt, QRegularExpression, Signal

from ..scripting.script_engine import ScriptEngine
from ..scripting.script_library import get_all, get_script_names

try:
    from ..icons_helper import load_icon
except ImportError:
    from PySide6.QtGui import QIcon
    def load_icon(name, size=16):
        return QIcon()


class PythonHighlighter(QSyntaxHighlighter):
    """Python syntax highlighter"""

    def __init__(self, document):
        super().__init__(document)
        self._rules = []

        # Keywords
        kw = r"\b(def|class|return|if|elif|else|for|while|try|except|finally|with|as|import|from|pass|break|continue|yield|lambda|and|or|not|in|is|None|True|False|print|self)\b"
        self._add(kw, "#569cd6", bold=True)

        # Strings
        self._add(r'"[^"\\]*(\\.[^"\\]*)*"', "#ce9178")
        self._add(r"'[^'\\]*(\\.[^'\\]*)*'", "#ce9178")

        # Numbers
        self._add(r"\b\d+\b", "#b5cea8")
        self._add(r"\b0x[0-9a-fA-F]+\b", "#b5cea8")

        # Comments
        self._add(r"#[^\n]*", "#6a9955", italic=True)

        # IDA APIs
        ida_apis = r"\b(idc|idaapi|idautils|ida_bytes|ida_funcs|ida_name|ida_kernwin|ida_lines|ida_segment|ida_ida|ida_idaapi)\b"
        self._add(ida_apis, "#4ec9b0", bold=True)

    def _add(self, pattern, color, bold=False, italic=False):
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))
        if bold:
            fmt.setFontWeight(QFont.Bold)
        if italic:
            fmt.setFontItalic(True)
        regex = QRegularExpression(pattern)
        self._rules.append((regex, fmt))

    def highlightBlock(self, text):
        for regex, fmt in self._rules:
            it = regex.globalMatch(text)
            while it.hasNext():
                m = it.next()
                self.setFormat(m.capturedStart(), m.capturedLength(), fmt)


class ScriptPanel(QWidget):
    """Script editor + runner"""

    def __init__(self, parent_window=None):
        super().__init__(parent_window)
        self.window = parent_window

        self.engine = ScriptEngine(parent_window.dxg if parent_window else None)
        self.library = get_all()

        self._build()

        # Load default script
        self.load_script("Hello World")

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ============ TOOLBAR ============
        toolbar = QWidget()
        toolbar.setStyleSheet("background-color: #2d2d30; border-bottom: 1px solid #3e3e42;")
        toolbar.setFixedHeight(36)

        tb_layout = QHBoxLayout(toolbar)
        tb_layout.setContentsMargins(8, 4, 8, 4)
        tb_layout.setSpacing(6)

        # Run button
        run_btn = QPushButton("▶ Run")
        run_btn.setIcon(load_icon("launch", 16))
        run_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e7a0e;
                color: white;
                border: none;
                padding: 5px 12px;
                border-radius: 3px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #1a9a1a; }
        """)
        run_btn.clicked.connect(self.run_script)
        tb_layout.addWidget(run_btn)

        # Clear button
        clear_btn = QPushButton("Clear")
        clear_btn.clicked.connect(self.clear_editor)
        tb_layout.addWidget(clear_btn)

        # Save button
        save_btn = QPushButton("Save")
        save_btn.clicked.connect(self.save_script)
        tb_layout.addWidget(save_btn)

        tb_layout.addStretch()

        # Library dropdown
        lib_label = QLabel("Library:")
        lib_label.setStyleSheet("color: #858585;")
        tb_layout.addWidget(lib_label)

        self.lib_combo = QComboBox()
        self.lib_combo.addItems(get_script_names())
        self.lib_combo.currentTextChanged.connect(self.load_script)
        self.lib_combo.setMinimumWidth(180)
        tb_layout.addWidget(self.lib_combo)

        layout.addWidget(toolbar)

        # ============ SPLITTER (Editor + Output) ============
        splitter = QSplitter(Qt.Vertical)

        # Editor
        editor_frame = QWidget()
        editor_layout = QVBoxLayout(editor_frame)
        editor_layout.setContentsMargins(0, 0, 0, 0)
        editor_layout.setSpacing(0)

        # Editor header
        ed_header = QLabel("  📝 Script Editor")
        ed_header.setStyleSheet(
            "background-color: #2d2d30; color: #4ec9b0; "
            "font-weight: bold; padding: 5px;"
        )
        ed_header.setFixedHeight(24)
        editor_layout.addWidget(ed_header)

        # Editor text
        self.editor = QPlainTextEdit()
        self.editor.setFont(QFont("Consolas", 10))
        self.editor.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: none;
                padding: 8px;
                selection-background-color: #094771;
            }
        """)
        self.editor.setLineWrapMode(QPlainTextEdit.NoWrap)
        self.editor.setTabStopDistance(40)

        self.highlighter = PythonHighlighter(self.editor.document())

        editor_layout.addWidget(self.editor)
        splitter.addWidget(editor_frame)

        # Output
        output_frame = QWidget()
        output_layout = QVBoxLayout(output_frame)
        output_layout.setContentsMargins(0, 0, 0, 0)
        output_layout.setSpacing(0)

        # Output header
        out_header = QLabel("  📜 Output")
        out_header.setStyleSheet(
            "background-color: #2d2d30; color: #dcdcaa; "
            "font-weight: bold; padding: 5px;"
        )
        out_header.setFixedHeight(24)
        output_layout.addWidget(out_header)

        # Output text
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 9))
        self.output.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1a1a1a;
                color: #d4d4d4;
                border: none;
                padding: 8px;
            }
        """)
        output_layout.addWidget(self.output)

        splitter.addWidget(output_frame)
        splitter.setSizes([500, 200])

        layout.addWidget(splitter)

        # Shortcuts
        QShortcut(QKeySequence("F5"), self, self.run_script)
        QShortcut(QKeySequence("Ctrl+S"), self, self.save_script)

    def load_script(self, name):
        """Load script from library"""
        if name in self.library:
            self.editor.setPlainText(self.library[name])

    def run_script(self):
        """Run current script"""
        code = self.editor.toPlainText()
        if not code.strip():
            return

        self.output.appendPlainText("─" * 60)
        self.output.appendPlainText(f"▶ Running script...")
        self.output.appendPlainText("")

        # Set output callback
        if self.window:
            # Redirect log
            original_log = self.window.log
            def custom_log(msg):
                self.output.appendPlainText(str(msg))
                original_log(msg)
            self.window.log = custom_log

        try:
            result = self.engine.run_script(code)

            if result["output"]:
                for line in result["output"].split("\n"):
                    if line.strip():
                        self.output.appendPlainText(line)

            if result["status"] == "error":
                self.output.appendPlainText(f"\n[X] Error: {result['error']}")
                if result.get("traceback"):
                    self.output.appendPlainText(result["traceback"])
            else:
                self.output.appendPlainText("\n✓ Script finished")

        except Exception as e:
            self.output.appendPlainText(f"[X] {e}")

        finally:
            # Restore
            if self.window:
                self.window.log = original_log

        # Scroll to end
        cursor = self.output.textCursor()
        cursor.movePosition(QTextCursor.End)
        self.output.setTextCursor(cursor)

    def clear_editor(self):
        self.editor.clear()

    def save_script(self):
        """Save current script"""
        from PySide6.QtWidgets import QFileDialog
        from pathlib import Path

        path, _ = QFileDialog.getSaveFileName(
            self, "Save Script",
            str(Path.home() / "script.py"),
            "Python Files (*.py)"
        )

        if path:
            Path(path).write_text(self.editor.toPlainText(), encoding="utf-8")
            self.output.appendPlainText(f"✓ Saved: {path}")

    def set_dxg(self, dxg):
        """Update DXG instance"""
        self.engine.set_dxg(dxg)
