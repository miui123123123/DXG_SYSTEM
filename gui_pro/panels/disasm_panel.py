"""
Disassembly Panel - Hex-Rays style with syntax coloring
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPlainTextEdit
from PySide6.QtGui import (
    QFont, QSyntaxHighlighter, QTextCharFormat, QColor,
    QTextCursor
)
from PySide6.QtCore import QRegularExpression, Signal, Qt


class AsmHighlighter(QSyntaxHighlighter):
    """x86-64 assembly syntax highlighter"""

    JUMPS = {"jmp", "je", "jne", "jz", "jnz", "jg", "jl", "jge", "jle",
             "ja", "jb", "jae", "jbe", "call", "ret", "loop"}
    KEYWORDS = {"mov", "movzx", "movsx", "lea", "push", "pop", "add", "sub",
                "mul", "div", "imul", "idiv", "and", "or", "xor", "not",
                "shl", "shr", "cmp", "test", "nop", "int", "syscall"}
    REGISTERS = {"rax", "rbx", "rcx", "rdx", "rsi", "rdi", "rsp", "rbp",
                 "r8", "r9", "r10", "r11", "r12", "r13", "r14", "r15",
                 "eax", "ebx", "ecx", "edx", "esi", "edi", "esp", "ebp",
                 "ax", "bx", "cx", "dx", "al", "bl", "cl", "dl"}

    def __init__(self, document):
        super().__init__(document)
        self._rules = []

        # Address (0x...)
        self._add_rule(r"\b0x[0-9a-fA-F]+\b", "#858585")

        # Comments (;...)
        self._add_rule(r";[^\n]*", "#6a9955")

        # Registers
        reg_pat = r"\b(" + "|".join(self.REGISTERS) + r")\b"
        self._add_rule(reg_pat, "#4ec9b0")

        # Jumps
        jump_pat = r"\b(" + "|".join(self.JUMPS) + r")\b"
        self._add_rule(jump_pat, "#c586c0")

        # Keywords
        kw_pat = r"\b(" + "|".join(self.KEYWORDS) + r")\b"
        self._add_rule(kw_pat, "#569cd6")

        # Numbers
        self._add_rule(r"\b\d+\b", "#b5cea8")

        # Strings
        self._add_rule(r'"[^"]*"', "#ce9178")

    def _add_rule(self, pattern, color):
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


class DisasmPanel(QWidget):
    """Disassembly view"""

    address_clicked = Signal(int)

    def __init__(self, parent_window=None):
        super().__init__(parent_window)
        self.window = parent_window
        self.current_addr = 0

        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Title bar
        title_bar = QWidget()
        title_bar.setStyleSheet("background-color: #2d2d30;")
        title_bar.setFixedHeight(24)

        title_layout = QHBoxLayout(title_bar)
        title_layout.setContentsMargins(8, 0, 8, 0)

        title = QLabel("💻 Disassembly")
        title.setStyleSheet("color: #4ec9b0; font-weight: bold;")
        title_layout.addWidget(title)
        title_layout.addStretch()

        self.addr_label = QLabel("0x00000000")
        self.addr_label.setStyleSheet("color: #dcdcaa; font-family: Consolas;")
        title_layout.addWidget(self.addr_label)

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
                padding: 4px;
                selection-background-color: #094771;
            }
        """)

        self.highlighter = AsmHighlighter(self.text.document())

        layout.addWidget(self.text)

    def set_disasm(self, asm_lines, base_addr=0):
        """Set assembly lines"""
        self.current_addr = base_addr
        self.text.setPlainText("\n".join(asm_lines))
        self.addr_label.setText(f"0x{base_addr:08x}")

        # Scroll to top
        cursor = self.text.textCursor()
        cursor.movePosition(QTextCursor.Start)
        self.text.setTextCursor(cursor)

    def set_addr(self, addr):
        self.current_addr = addr
        self.addr_label.setText(f"0x{addr:08x}")
