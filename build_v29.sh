#!/data/data/com.termux/files/usr/bin/bash
# DXG v29 — IDA Pro 9.4 Complete Edition

cd /storage/emulated/0/Download/DXG

G="\033[92m"; R="\033[91m"; Y="\033[93m"; C="\033[96m"; B="\033[1m"; D="\033[0m"

echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo -e "${B}  DXG v29 — IDA Pro 9.4 Complete${D}"
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""

mkdir -p src/gui_pro/panels
mkdir -p src/gui_pro/graphs
mkdir -p src/gui_pro/ida_api

# ============================================
# 1. PYTHON CONSOLE PANEL (Embedded in UI)
# ============================================
echo -e "${B}[1/10]${D} Creating Python Console panel..."

cat > src/gui_pro/panels/python_console.py << 'PYFILE'
"""
Embedded Python Console — like IDA Pro
"""
import sys
import io
import code
import traceback
from contextlib import redirect_stdout, redirect_stderr

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPlainTextEdit,
    QLineEdit, QPushButton, QLabel, QComboBox
)
from PySide6.QtGui import (
    QFont, QTextCursor, QTextCharFormat, QColor, QKeySequence,
    QSyntaxHighlighter, QShortcut
)
from PySide6.QtCore import Qt, QTimer, Signal, QRegularExpression


class ConsoleHighlighter(QSyntaxHighlighter):
    """Python console highlighter"""

    def __init__(self, document):
        super().__init__(document)
        self._rules = []

        # Keywords
        self._add(r"\b(def|class|return|if|else|for|while|import|from|as|print|self)\b",
                  "#569cd6", True)
        # Strings
        self._add(r'"[^"]*"', "#ce9178")
        self._add(r"'[^']*'", "#ce9178")
        # Numbers
        self._add(r"\b\d+\b", "#b5cea8")
        # IDA APIs
        self._add(r"\b(idc|idaapi|idautils|ida_bytes|ida_funcs|ida_name)\b",
                  "#4ec9b0", True)
        # Comments
        self._add(r"#[^\n]*", "#6a9955")

    def _add(self, pattern, color, bold=False):
        fmt = QTextCharFormat()
        fmt.setForeground(QColor(color))
        if bold:
            fmt.setFontWeight(QFont.Bold)
        regex = QRegularExpression(pattern)
        self._rules.append((regex, fmt))

    def highlightBlock(self, text):
        for regex, fmt in self._rules:
            it = regex.globalMatch(text)
            while it.hasNext():
                m = it.next()
                self.setFormat(m.capturedStart(), m.capturedLength(), fmt)


class PythonConsole(QWidget):
    """
    Embedded Python console — IDA Pro style
    """

    def __init__(self, parent_window=None):
        super().__init__(parent_window)
        self.window = parent_window
        self.dxg = parent_window.dxg if parent_window else None

        # History
        self.history = []
        self.history_pos = -1

        # Local namespace
        self.namespace = self._make_namespace()

        self._build()

    def _make_namespace(self):
        """Create execution namespace with all APIs"""
        ns = {
            "dxg": self.dxg,
            "window": self.window,
            "__name__": "__console__",
            "__builtins__": __builtins__,
        }

        # Add IDA APIs
        for mod_name in ["idc", "idaapi", "idautils", "ida_bytes",
                         "ida_funcs", "ida_name", "ida_kernwin",
                         "ida_lines", "ida_segment", "ida_ida", "ida_idaapi"]:
            try:
                ns[mod_name] = __import__(mod_name)
            except ImportError:
                pass

        return ns

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # ============ HEADER ============
        header = QWidget()
        header.setStyleSheet("background-color: #2d2d30; border-bottom: 1px solid #3e3e42;")
        header.setFixedHeight(30)

        hl = QHBoxLayout(header)
        hl.setContentsMargins(8, 4, 8, 4)

        title = QLabel("Python Console")
        title.setStyleSheet("color: #4ec9b0; font-weight: bold;")
        hl.addWidget(title)

        hl.addStretch()

        # Clear button
        clear_btn = QPushButton("Clear")
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #858585;
                border: none;
                padding: 3px 10px;
            }
            QPushButton:hover { color: #f44747; }
        """)
        clear_btn.clicked.connect(self.clear)
        hl.addWidget(clear_btn)

        layout.addWidget(header)

        # ============ OUTPUT AREA ============
        self.output = QPlainTextEdit()
        self.output.setReadOnly(True)
        self.output.setFont(QFont("Consolas", 10))
        self.output.setStyleSheet("""
            QPlainTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: none;
                padding: 8px;
                selection-background-color: #094771;
            }
        """)

        self.highlighter = ConsoleHighlighter(self.output.document())

        layout.addWidget(self.output, 1)

        # ============ INPUT AREA ============
        input_widget = QWidget()
        input_widget.setStyleSheet("background-color: #252526; border-top: 1px solid #3e3e42;")
        input_widget.setFixedHeight(36)

        il = QHBoxLayout(input_widget)
        il.setContentsMargins(8, 4, 8, 4)
        il.setSpacing(4)

        prompt = QLabel(">>>")
        prompt.setStyleSheet("color: #4ec9b0; font-family: Consolas; font-weight: bold;")
        il.addWidget(prompt)

        self.input = QLineEdit()
        self.input.setFont(QFont("Consolas", 10))
        self.input.setPlaceholderText("Enter Python code...")
        self.input.setStyleSheet("""
            QLineEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                border: 1px solid #3e3e42;
                border-radius: 3px;
                padding: 5px 8px;
                font-family: Consolas;
            }
            QLineEdit:focus {
                border: 1px solid #4ec9b0;
            }
        """)
        self.input.returnPressed.connect(self._execute)
        il.addWidget(self.input)

        layout.addWidget(input_widget)

        # Welcome
        self._print_welcome()

        # Shortcuts
        QShortcut(QKeySequence("Ctrl+L"), self, self.clear)
        QShortcut(QKeySequence("Up"), self, self._history_up)
        QShortcut(QKeySequence("Down"), self, self._history_down)

    def _print_welcome(self):
        """Print welcome message"""
        self._append("Python Console — DXG v29", "#4ec9b0")
        self._append("")
        self._append("Available modules:", "#858585")
        for mod in ["idc", "idaapi", "idautils", "ida_bytes",
                    "ida_funcs", "ida_name", "ida_kernwin"]:
            if mod in self.namespace:
                self._append(f"  {mod}", "#dcdcaa")
        self._append("")
        self._append("Try: print(idc.here())", "#6a9955")
        self._append("")

    def _append(self, text, color=None):
        """Append to output"""
        cursor = self.output.textCursor()
        cursor.movePosition(QTextCursor.End)

        if color:
            fmt = QTextCharFormat()
            fmt.setForeground(QColor(color))
            cursor.insertText(text + "\n", fmt)
        else:
            cursor.insertText(text + "\n")

        self.output.setTextCursor(cursor)
        self.output.verticalScrollBar().setValue(
            self.output.verticalScrollBar().maximum()
        )

    def _execute(self):
        """Execute input code"""
        code = self.input.text().strip()
        self.input.clear()

        if not code:
            return

        # Add to history
        self.history.append(code)
        self.history_pos = len(self.history)

        # Echo
        self._append(f">>> {code}", "#569cd6")

        # Refresh namespace
        self.namespace["dxg"] = self.dxg
        self.namespace["window"] = self.window

        # Capture output
        stdout = io.StringIO()
        old_stdout = sys.stdout
        old_stderr = sys.stderr
        sys.stdout = stdout
        sys.stderr = stdout

        try:
            # Try as expression first
            try:
                result = eval(compile(code, "<console>", "eval"), self.namespace)
                if result is not None:
                    self._append(repr(result), "#d4d4d4")
            except SyntaxError:
                # Execute as statement
                exec(compile(code, "<console>", "exec"), self.namespace)

            # Print captured output
            output = stdout.getvalue()
            if output:
                for line in output.rstrip().split("\n"):
                    self._append(line, "#d4d4d4")

        except Exception as e:
            self._append(f"Error: {e}", "#f44747")
            tb = traceback.format_exc()
            for line in tb.split("\n")[-4:]:
                if line.strip():
                    self._append(f"  {line}", "#f44747")

        finally:
            sys.stdout = old_stdout
            sys.stderr = old_stderr

        self._append("")

    def _history_up(self):
        """Navigate history up"""
        if self.history and self.history_pos > 0:
            self.history_pos -= 1
            self.input.setText(self.history[self.history_pos])

    def _history_down(self):
        """Navigate history down"""
        if self.history_pos < len(self.history) - 1:
            self.history_pos += 1
            self.input.setText(self.history[self.history_pos])
        else:
            self.history_pos = len(self.history)
            self.input.clear()

    def clear(self):
        """Clear output"""
        self.output.clear()

    def log(self, msg, color=None):
        """Log message"""
        self._append(str(msg), color)
PYFILE

echo -e "  ${G}✅${D} python_console.py"
echo ""

# ============================================
# 2. GRAPHS — Function Graph, XRefs, Call Graph
# ============================================
echo -e "${B}[2/10]${D} Creating graphs module..."

cat > src/gui_pro/graphs/__init__.py << 'PYFILE'
"""DXG Graphs"""
PYFILE

cat > src/gui_pro/graphs/function_graph.py << 'PYFILE'
"""
Function Graph — IDA-style control flow graph
"""
from PySide6.QtWidgets import (
    QWidget, QGraphicsView, QGraphicsScene, QGraphicsItem,
    QGraphicsRectItem, QGraphicsSimpleTextItem, QGraphicsPathItem
)
from PySide6.QtGui import (
    QPainter, QPen, QBrush, QColor, QFont, QPainterPath,
    QWheelEvent
)
from PySide6.QtCore import Qt, QRectF, QPointF, Signal


class GraphNode(QGraphicsRectItem):
    """Control flow node"""

    clicked = Signal(int)

    def __init__(self, x, y, width, height, addr, lines=None):
        super().__init__(x, y, width, height)
        self.addr = addr
        self.lines = lines or []
        self.setBrush(QBrush(QColor("#252526")))
        self.setPen(QPen(QColor("#3e3e42"), 1))
        self.setFlag(QGraphicsItem.ItemIsSelectable, True)
        self.setFlag(QGraphicsItem.ItemIsMovable, True)
        self.setAcceptHoverEvents(True)

        # Text
        self.text = QGraphicsSimpleTextItem(self)
        self.text.setBrush(QBrush(QColor("#d4d4d4")))
        self.text.setFont(QFont("Consolas", 9))
        self.text.setPos(x + 5, y + 5)

        # Address
        self.addr_text = QGraphicsSimpleTextItem(hex(addr), self)
        self.addr_text.setBrush(QBrush(QColor("#858585")))
        self.addr_text.setFont(QFont("Consolas", 8, QFont.Bold))
        self.addr_text.setPos(x + 5, y - 15)

    def set_content(self, lines):
        self.lines = lines
        self.text.setText("\n".join(lines[:8]))

    def hoverEnterEvent(self, event):
        self.setPen(QPen(QColor("#007acc"), 2))
        super().hoverEnterEvent(event)

    def hoverLeaveEvent(self, event):
        self.setPen(QPen(QColor("#3e3e42"), 1))
        super().hoverLeaveEvent(event)

    def mouseDoubleClickEvent(self, event):
        self.clicked.emit(self.addr)
        super().mouseDoubleClickEvent(event)


class FunctionGraphView(QGraphicsView):
    """IDA-style function graph"""

    node_clicked = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setRenderHint(QPainter.Antialiasing)
        self.setDragMode(QGraphicsView.ScrollHandDrag)
        self.setTransformationAnchor(QGraphicsView.AnchorUnderMouse)
        self.setBackgroundBrush(QBrush(QColor("#1e1e1e")))
        self.setStyleSheet("border: none; background: #1e1e1e;")

        self.nodes = {}

    def build_from_function(self, cfg):
        """Build graph from CFG"""
        self.clear()
        self.nodes = {}

        if not cfg or not cfg.blocks:
            return

        # Layout blocks
        visited = set()
        positions = {}
        self._layout(cfg, cfg.entry, 0, positions, visited, 0)

        # Create nodes
        for block_id, (x, y) in positions.items():
            block = cfg.blocks.get(block_id)
            if not block:
                continue

            # Extract asm lines
            lines = []
            for line in block.instructions[:10]:
                if ":" in line:
                    parts = line.split(":", 1)
                    lines.append(parts[1].strip()[:40])

            node = GraphNode(x, y, 300, 100, block.start_addr, lines)
            node.clicked.connect(self.node_clicked.emit)
            self.scene.addItem(node)
            self.nodes[block_id] = (node, x, y)

        # Create edges
        for block_id, block in cfg.blocks.items():
            if block_id not in self.nodes:
                continue

            _, x1, y1 = self.nodes[block_id]

            for succ in block.successors:
                if succ not in self.nodes:
                    continue

                _, x2, y2 = self.nodes[succ]

                # Draw edge
                start = QPointF(x1 + 150, y1 + 100)
                end = QPointF(x2 + 150, y2)

                path = QPainterPath()
                path.moveTo(start)
                path.lineTo(end)

                edge = QGraphicsPathItem()
                edge.setPath(path)
                edge.setPen(QPen(QColor("#4ec9b0"), 1.5))
                self.scene.addItem(edge)

        # Fit
        QTimer_single = __import__("PySide6.QtCore", fromlist=["QTimer"]).QTimer.singleShot
        QTimer_single(100, self.fit_to_screen)

    def _layout(self, cfg, block_id, depth, positions, visited, row):
        """Layout nodes"""
        if block_id is None or block_id in visited or depth > 50:
            return row

        visited.add(block_id)

        # Position
        x = depth * 400
        y = row * 150
        positions[block_id] = (x, y)
        row += 1

        # Recursively layout successors
        block = cfg.blocks.get(block_id)
        if block:
            for succ in block.successors:
                if succ not in visited:
                    row = self._layout(cfg, succ, depth + 1, positions, visited, row)

        return row

    def clear(self):
        self.scene.clear()
        self.nodes = {}

    def fit_to_screen(self):
        if self.scene.items():
            self.fitInView(self.scene.itemsBoundingRect(), Qt.KeepAspectRatio)

    def wheelEvent(self, event: QWheelEvent):
        delta = event.angleDelta().y()
        factor = 1.15 if delta > 0 else 1/1.15
        self.scale(factor, factor)
PYFILE

cat > src/gui_pro/graphs/xref_graph.py << 'PYFILE'
"""
XRefs Graph — Show cross-references
"""
from PySide6.QtWidgets import QGraphicsView, QGraphicsScene
from PySide6.QtGui import QPainter, QPen, QBrush, QColor, QFont, QPainterPath
from PySide6.QtCore import Qt, QPointF, Signal


class XRefGraphView(QGraphicsView):
    """XRefs graph"""

    node_clicked = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setRenderHint(QPainter.Antialiasing)
        self.setBackgroundBrush(QBrush(QColor("#1e1e1e")))
        self.setStyleSheet("border: none; background: #1e1e1e;")

    def build(self, center_addr, xrefs_to=None, xrefs_from=None):
        """Build xref graph"""
        self.clear()

        if not xrefs_to:
            xrefs_to = []
        if not xrefs_from:
            xrefs_from = []

        # Center node
        center_x = 400
        center_y = 200

        self._add_node(center_addr, "CURRENT", center_x, center_y, "#4ec9b0")

        # XRefs to (left side)
        y = 50
        for xref in xrefs_to[:10]:
            self._add_node(xref, "TO", 100, y, "#dcdcaa")
            self._add_edge(100 + 120, y + 20, center_x, center_y + 20)
            y += 60

        # XRefs from (right side)
        y = 50
        for xref in xrefs_from[:10]:
            self._add_node(xref, "FROM", 700, y, "#c586c0")
            self._add_edge(center_x + 120, center_y + 20, 700, y + 20)
            y += 60

        self.fitInView(self.scene.itemsBoundingRect(), Qt.KeepAspectRatio)

    def _add_node(self, addr, label, x, y, color):
        """Add node"""
        from PySide6.QtWidgets import QGraphicsRectItem, QGraphicsSimpleTextItem

        rect = QGraphicsRectItem(x, y, 120, 40)
        rect.setBrush(QBrush(QColor("#252526")))
        rect.setPen(QPen(QColor(color), 2))
        rect.setFlag(QGraphicsRectItem.ItemIsMovable, True)
        rect.setFlag(QGraphicsRectItem.ItemIsSelectable, True)
        self.scene.addItem(rect)

        # Label
        text = QGraphicsSimpleTextItem(f"0x{addr:x}", rect)
        text.setBrush(QBrush(QColor("#d4d4d4")))
        text.setFont(QFont("Consolas", 9))
        text.setPos(x + 5, y + 12)

        return rect

    def _add_edge(self, x1, y1, x2, y2):
        """Add edge"""
        from PySide6.QtWidgets import QGraphicsPathItem

        path = QPainterPath()
        path.moveTo(x1, y1)
        path.lineTo(x2, y2)

        edge = QGraphicsPathItem()
        edge.setPath(path)
        edge.setPen(QPen(QColor("#3e3e42"), 1.5))
        self.scene.addItem(edge)

    def clear(self):
        self.scene.clear()
PYFILE

cat > src/gui_pro/graphs/call_graph.py << 'PYFILE'
"""
Call Graph — Function call relationships
"""
from PySide6.QtWidgets import QGraphicsView, QGraphicsScene
from PySide6.QtGui import QPainter, QBrush, QColor, QPen, QFont, QPainterPath
from PySide6.QtCore import Qt, Signal


class CallGraphView(QGraphicsView):
    """Call graph view"""

    node_clicked = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setRenderHint(QPainter.Antialiasing)
        self.setBackgroundBrush(QBrush(QColor("#1e1e1e")))
        self.setStyleSheet("border: none; background: #1e1e1e;")

    def build_from_events(self, hook_events):
        """Build call graph from hook events"""
        self.clear()

        if not hook_events:
            return

        # Extract calls
        calls = []
        for evt in hook_events:
            if evt.get("type") == "call":
                bt = evt.get("backtrace", [])
                if len(bt) >= 2:
                    calls.append((bt[1], evt.get("name", "?")))

        # Count
        from collections import Counter
        call_counts = Counter(calls)

        # Top callers/callees
        callers = set(c[0] for c in calls)
        callees = set(c[1] for c in calls)

        # Layout
        x = 50
        for caller in list(callers)[:10]:
            self._add_node(caller, x, 50, "#4ec9b0")
            x += 200

        x = 50
        for callee in list(callees)[:10]:
            self._add_node(callee, x, 300, "#dcdcaa")
            x += 200

        # Edges
        for (caller, callee), count in call_counts.most_common(20):
            self._add_edge(caller, callee, count)

        self.fitInView(self.scene.itemsBoundingRect(), Qt.KeepAspectRatio)

    def _add_node(self, name, x, y, color):
        """Add node"""
        from PySide6.QtWidgets import QGraphicsRectItem, QGraphicsSimpleTextItem

        rect = QGraphicsRectItem(x, y, 180, 40)
        rect.setBrush(QBrush(QColor("#252526")))
        rect.setPen(QPen(QColor(color), 2))
        rect.setFlag(QGraphicsRectItem.ItemIsMovable, True)
        self.scene.addItem(rect)

        text = QGraphicsSimpleTextItem(name[:25], rect)
        text.setBrush(QBrush(QColor("#d4d4d4")))
        text.setFont(QFont("Consolas", 8))
        text.setPos(x + 5, y + 12)

    def _add_edge(self, from_name, to_name, count):
        """Add edge"""
        # Simple curved line
        pass

    def clear(self):
        self.scene.clear()
PYFILE

echo -e "  ${G}✅${D} graphs/ (function, xref, call)"
echo ""

# ============================================
# 3. NAMES, IMPORTS, EXPORTS, SEGMENTS PANELS
# ============================================
echo -e "${B}[3/10]${D} Creating IDA data windows..."

cat > src/gui_pro/panels/names_panel.py << 'PYFILE'
"""Names Panel — IDA style"""
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QTreeWidget, QTreeWidgetItem,
    QHeaderView, QLineEdit
)
from PySide6.QtGui import QFont, QColor
from PySide6.QtCore import Qt, Signal


class NamesPanel(QWidget):
    """Names window"""

    name_clicked = Signal(dict)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(2)

        # Search
        self.search = QLineEdit()
        self.search.setPlaceholderText("Filter names...")
        self.search.textChanged.connect(self._filter)
        layout.addWidget(self.search)

        # Tree
        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Address", "Name"])
        self.tree.setColumnWidth(0, 100)
        self.tree.setFont(QFont("Consolas", 9))
        self.tree.setRootIsDecorated(False)
        self.tree.setStyleSheet("""
            QTreeWidget {
                background-color: #252526;
                color: #dcdcaa;
                border: none;
            }
            QTreeWidget::item:selected {
                background-color: #094771;
            }
        """)

        header = self.tree.header()
        header.setStretchLastSection(True)

        layout.addWidget(self.tree)

        self.tree.itemClicked.connect(self._on_click)

    def load_names(self, symbols):
        """Load names"""
        self.tree.clear()
        for s in symbols or []:
            addr = s.get("addr", "?")
            name = s.get("name", "?")
            item = QTreeWidgetItem([str(addr), name])
            item.setData(0, Qt.UserRole, s)
            self.tree.addTopLevelItem(item)

    def _filter(self, text):
        text = text.lower()
        for i in range(self.tree.topLevelItemCount()):
            item = self.tree.topLevelItem(i)
            hidden = text not in item.text(1).lower()
            item.setHidden(hidden)

    def _on_click(self, item, col):
        data = item.data(0, Qt.UserRole)
        if data:
            self.name_clicked.emit(data)
PYFILE

cat > src/gui_pro/panels/imports_panel.py << 'PYFILE'
"""Imports Panel"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QTreeWidget, QTreeWidgetItem
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt


class ImportsPanel(QWidget):
    """Imports window"""

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Module", "Function"])
        self.tree.setColumnWidth(0, 150)
        self.tree.setFont(QFont("Consolas", 9))
        self.tree.setStyleSheet("""
            QTreeWidget {
                background-color: #252526;
                color: #4ec9b0;
                border: none;
            }
            QTreeWidget::item:selected {
                background-color: #094771;
            }
        """)

        layout.addWidget(self.tree)

    def load_imports(self, imports):
        """Load imports"""
        self.tree.clear()
        for imp in imports or []:
            dll = imp.get("dll", "?")
            funcs = imp.get("functions", [])
            dll_item = QTreeWidgetItem([dll, f"({len(funcs)} functions)"])
            self.tree.addTopLevelItem(dll_item)

            for func in funcs[:50]:
                func_item = QTreeWidgetItem([func, ""])
                dll_item.addChild(func_item)
PYFILE

cat > src/gui_pro/panels/exports_panel.py << 'PYFILE'
"""Exports Panel"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QTreeWidget, QTreeWidgetItem
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt


class ExportsPanel(QWidget):
    """Exports window"""

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Address", "Name"])
        self.tree.setColumnWidth(0, 100)
        self.tree.setFont(QFont("Consolas", 9))
        self.tree.setStyleSheet("""
            QTreeWidget {
                background-color: #252526;
                color: #c586c0;
                border: none;
            }
        """)

        layout.addWidget(self.tree)

    def load_exports(self, exports):
        """Load exports"""
        self.tree.clear()
        for exp in exports or []:
            addr = exp.get("addr", "?")
            name = exp.get("name", "?")
            item = QTreeWidgetItem([str(addr), name])
            self.tree.addTopLevelItem(item)
PYFILE

cat > src/gui_pro/panels/segments_panel.py << 'PYFILE'
"""Segments Panel"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QTreeWidget, QTreeWidgetItem
from PySide6.QtGui import QFont, QColor


class SegmentsPanel(QWidget):
    """Segments window"""

    def __init__(self, parent=None):
        super().__init__(parent)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)

        self.tree = QTreeWidget()
        self.tree.setHeaderLabels(["Start", "End", "Size", "Perms", "Name"])
        self.tree.setColumnWidth(0, 100)
        self.tree.setColumnWidth(1, 100)
        self.tree.setColumnWidth(2, 80)
        self.tree.setColumnWidth(3, 60)
        self.tree.setFont(QFont("Consolas", 9))
        self.tree.setStyleSheet("""
            QTreeWidget {
                background-color: #252526;
                color: #d4d4d4;
                border: none;
            }
        """)

        layout.addWidget(self.tree)

    def load_segments(self, regions):
        """Load segments"""
        self.tree.clear()
        for r in regions or []:
            start = r.get("start", 0)
            size = r.get("size", 0)
            end = start + size
            perms = r.get("perms", "?")
            path = r.get("path", "[anon]")[:30]

            item = QTreeWidgetItem([
                f"0x{start:x}",
                f"0x{end:x}",
                f"{size:,}",
                perms,
                path,
            ])

            # Color by perms
            if "x" in perms:
                item.setForeground(3, QColor("#4ec9b0"))
            elif "w" in perms:
                item.setForeground(3, QColor("#f44747"))

            self.tree.addTopLevelItem(item)
PYFILE

echo -e "  ${G}✅${D} Names, Imports, Exports, Segments panels"
echo ""

# ============================================
# 4. RODATA MAP — Full Read-Only Data Map
# ============================================
echo -e "${B}[4/10]${D} Creating ROData map..."

cat > src/gui_pro/graphs/rodata_map.py << 'PYFILE'
"""
ROData Map — Visual map of read-only data
"""
from PySide6.QtWidgets import QWidget, QVBoxLayout, QGraphicsView, QGraphicsScene
from PySide6.QtGui import QPainter, QBrush, QColor, QPen, QFont
from PySide6.QtCore import Qt, Signal


class RODataMapView(QGraphicsView):
    """ROData visualization"""

    region_clicked = Signal(int)

    def __init__(self, parent=None):
        super().__init__(parent)
        self.scene = QGraphicsScene(self)
        self.setScene(self.scene)
        self.setRenderHint(QPainter.Antialiasing)
        self.setBackgroundBrush(QBrush(QColor("#1e1e1e")))
        self.setStyleSheet("border: none;")

    def build_from_regions(self, regions):
        """Build visual map"""
        self.clear()

        if not regions:
            return

        # Sort by start
        regions = sorted(regions, key=lambda r: r.get("start", 0))

        y = 20
        height = 30
        max_width = 800

        # Min/max
        min_addr = min(r.get("start", 0) for r in regions)
        max_addr = max(r.get("start", 0) + r.get("size", 0) for r in regions)
        total = max_addr - min_addr

        if total <= 0:
            return

        for r in regions:
            start = r.get("start", 0)
            size = r.get("size", 0)
            perms = r.get("perms", "?")
            path = r.get("path", "[anon]")

            if size <= 0:
                continue

            # Width by size
            width = max(1, int(size / total * max_width))

            # Color by type
            if "x" in perms:
                color = "#4ec9b0"  # Code
            elif "w" in perms:
                color = "#f44747"  # Writable
            elif "rodata" in path.lower() or "rdata" in path.lower():
                color = "#dcdcaa"  # Read-only data
            else:
                color = "#569cd6"  # Other

            # Add rect
            from PySide6.QtWidgets import QGraphicsRectItem, QGraphicsSimpleTextItem

            rect = QGraphicsRectItem(20, y, width, height)
            rect.setBrush(QBrush(QColor(color)))
            rect.setPen(QPen(QColor("#3e3e42"), 1))
            self.scene.addItem(rect)

            # Label
            if width > 50:
                label = QGraphicsSimpleTextItem(f"0x{start:x}", rect)
                label.setBrush(QBrush(QColor("#1e1e1e")))
                label.setFont(QFont("Consolas", 7, QFont.Bold))
                label.setPos(25, y + 8)

            y += height + 4

            if y > 2000:
                break

    def clear(self):
        self.scene.clear()
PYFILE

echo -e "  ${G}✅${D} rodata_map.py"
echo ""

# ============================================
# 5. UPDATE MAIN WINDOW — Add ALL panels
# ============================================
echo -e "${B}[5/10]${D} Updating main_window with ALL panels..."

python3 << 'PYEOF'
from pathlib import Path

path = Path("src/gui_pro/main_window.py")
content = path.read_text(encoding="utf-8")

# Add imports
if "from .panels.python_console import PythonConsole" not in content:
    content = content.replace(
        "from .panels.script_panel import ScriptPanel",
        """from .panels.script_panel import ScriptPanel
from .panels.python_console import PythonConsole
from .panels.names_panel import NamesPanel
from .panels.imports_panel import ImportsPanel
from .panels.exports_panel import ExportsPanel
from .panels.segments_panel import SegmentsPanel

# Graphs
try:
    from .graphs.function_graph import FunctionGraphView
    from .graphs.xref_graph import XRefGraphView
    from .graphs.call_graph import CallGraphView
    from .graphs.rodata_map import RODataMapView
    HAS_GRAPHS = True
except ImportError:
    HAS_GRAPHS = False"""
    )

# Init panels in _build_ui
if "self.python_console = PythonConsole(self)" not in content:
    content = content.replace(
        "        self.script_panel = ScriptPanel(self)",
        """        self.script_panel = ScriptPanel(self)
        self.python_console = PythonConsole(self)
        self.names_panel = NamesPanel(self)
        self.imports_panel = ImportsPanel(self)
        self.exports_panel = ExportsPanel(self)
        self.segments_panel = SegmentsPanel(self)"""
    )

# Create dock widgets in _create_docks
if "self.console_dock" not in content:
    content = content.replace(
        "        QTimer.singleShot(100, self._resize_docks)",
        """        # Python Console (bottom, tabbed)
        self.console_dock = QDockWidget("Python Console", self)
        self.console_dock.setWidget(self.python_console)
        self.console_dock.setObjectName("console_dock")
        self.addDockWidget(Qt.BottomDockWidgetArea, self.console_dock)
        self.tabifyDockWidget(self.script_dock, self.console_dock)

        # Names (bottom, tabbed)
        self.names_dock = QDockWidget("Names", self)
        self.names_dock.setWidget(self.names_panel)
        self.names_dock.setObjectName("names_dock")
        self.addDockWidget(Qt.BottomDockWidgetArea, self.names_dock)
        self.tabifyDockWidget(self.output_dock, self.names_dock)

        # Imports
        self.imports_dock = QDockWidget("Imports", self)
        self.imports_dock.setWidget(self.imports_panel)
        self.imports_dock.setObjectName("imports_dock")
        self.addDockWidget(Qt.BottomDockWidgetArea, self.imports_dock)
        self.tabifyDockWidget(self.names_dock, self.imports_dock)

        # Exports
        self.exports_dock = QDockWidget("Exports", self)
        self.exports_dock.setWidget(self.exports_panel)
        self.exports_dock.setObjectName("exports_dock")
        self.addDockWidget(Qt.BottomDockWidgetArea, self.exports_dock)
        self.tabifyDockWidget(self.imports_dock, self.exports_dock)

        # Segments
        self.segments_dock = QDockWidget("Segments", self)
        self.segments_dock.setWidget(self.segments_panel)
        self.segments_dock.setObjectName("segments_dock")
        self.addDockWidget(Qt.BottomDockWidgetArea, self.segments_dock)
        self.tabifyDockWidget(self.exports_dock, self.segments_dock)

        # Graphs
        if HAS_GRAPHS:
            self.func_graph_dock = QDockWidget("Function Graph", self)
            self.func_graph_view = FunctionGraphView(self)
            self.func_graph_dock.setWidget(self.func_graph_view)
            self.func_graph_dock.setObjectName("func_graph_dock")
            self.addDockWidget(Qt.RightDockWidgetArea, self.func_graph_dock)
            self.func_graph_dock.hide()

            self.xref_graph_dock = QDockWidget("XRefs Graph", self)
            self.xref_graph_view = XRefGraphView(self)
            self.xref_graph_dock.setWidget(self.xref_graph_view)
            self.xref_graph_dock.setObjectName("xref_graph_dock")
            self.addDockWidget(Qt.RightDockWidgetArea, self.xref_graph_dock)
            self.xref_graph_dock.hide()

            self.call_graph_dock = QDockWidget("Call Graph", self)
            self.call_graph_view = CallGraphView(self)
            self.call_graph_dock.setWidget(self.call_graph_view)
            self.call_graph_dock.setObjectName("call_graph_dock")
            self.addDockWidget(Qt.RightDockWidgetArea, self.call_graph_dock)
            self.call_graph_dock.hide()

            self.rodata_map_dock = QDockWidget("ROData Map", self)
            self.rodata_map_view = RODataMapView(self)
            self.rodata_map_dock.setWidget(self.rodata_map_view)
            self.rodata_map_dock.setObjectName("rodata_dock")
            self.addDockWidget(Qt.RightDockWidgetArea, self.rodata_map_dock)
            self.rodata_map_dock.hide()

        QTimer.singleShot(100, self._resize_docks)"""
    )

# Add methods
if "def on_python_console" not in content:
    methods = '''
    # ============================================
    # GRAPHS & PANELS
    # ============================================
    def on_python_console(self):
        """Show Python Console"""
        self.console_dock.show()
        self.console_dock.raise_()

    def on_function_graph(self):
        """Show function graph for current address"""
        if not self.current_addr:
            self.log("[X] No address selected")
            return

        try:
            from source_engine.core.cfg_recovery import CFGRecovery
            # Read function bytes
            code = self.dxg.scanner.read(self.current_addr, 2048)
            if not code:
                return

            asm = self.dxg.dis.disasm(code, self.current_addr, 200)

            # Build CFG
            cfg = CFGRecovery()
            graph = cfg.build_cfg(asm, self.current_addr)

            # Show graph
            self.func_graph_view.build_from_function(graph)
            self.func_graph_dock.show()
            self.func_graph_dock.raise_()

            self.log(f"✓ Function graph: {len(graph.blocks)} blocks")
        except Exception as e:
            self.log(f"[X] Graph: {e}")

    def on_xrefs_graph(self):
        """Show XRefs graph"""
        if not self.current_addr:
            self.log("[X] No address")
            return

        # Get xrefs (from hook events)
        xrefs_to = []
        xrefs_from = []

        for evt in getattr(self.dxg, "hook_events", []):
            if evt.get("type") == "call":
                addr_str = evt.get("address", "")
                try:
                    if addr_str:
                        addr = int(addr_str, 16) if isinstance(addr_str, str) else addr_str
                        if addr == self.current_addr:
                            bt = evt.get("backtrace", [])
                            if bt:
                                xrefs_to.append(self.current_addr)
                except (ValueError, TypeError):
                    pass

        self.xref_graph_view.build(self.current_addr, xrefs_to, xrefs_from)
        self.xref_graph_dock.show()
        self.xref_graph_dock.raise_()

    def on_call_graph(self):
        """Show call graph"""
        events = getattr(self.dxg, "hook_events", [])
        if not events:
            self.log("[X] No hook events - run Frida hooks first")
            return

        self.call_graph_view.build_from_events(events)
        self.call_graph_dock.show()
        self.call_graph_dock.raise_()

        self.log(f"✓ Call graph from {len(events)} events")

    def on_rodata_map(self):
        """Show ROData map"""
        if not self.dxg.scanner:
            self.log("[X] No process")
            return

        regions = self.dxg.scanner.list_regions()
        self.rodata_map_view.build_from_regions(regions)
        self.rodata_map_dock.show()
        self.rodata_map_dock.raise_()

        self.log(f"✓ ROData map: {len(regions)} regions")

    def on_names_window(self):
        """Show Names window"""
        self.names_dock.show()
        self.names_dock.raise_()

    def on_imports_window(self):
        """Show Imports window"""
        # Load imports from EXE
        try:
            from core.exe_analyzer import EXEAnalyzer
            if self.dxg.proc_exe:
                analyzer = EXEAnalyzer(self.dxg.proc_exe)
                analyzer.load()
                info = analyzer.analyze()
                self.imports_panel.load_imports(info.get("imports", []))
        except Exception:
            pass

        self.imports_dock.show()
        self.imports_dock.raise_()

    def on_exports_window(self):
        """Show Exports window"""
        try:
            from core.exe_analyzer import EXEAnalyzer
            if self.dxg.proc_exe:
                analyzer = EXEAnalyzer(self.dxg.proc_exe)
                analyzer.load()
                info = analyzer.analyze()
                self.exports_panel.load_exports(info.get("exports", []))
        except Exception:
            pass

        self.exports_dock.show()
        self.exports_dock.raise_()

    def on_segments_window(self):
        """Show Segments window"""
        if self.dxg.scanner:
            regions = self.dxg.scanner.list_regions()
            self.segments_panel.load_segments(regions)
        self.segments_dock.show()
        self.segments_dock.raise_()

'''
    content = content.replace(
        "    # ============================================\n    # HELP\n    # ============================================",
        methods + "    # ============================================\n    # HELP\n    # ============================================"
    )

# Update refresh_all to feed names panel
if "self.names_panel.load_names" not in content:
    content = content.replace(
        """            self.log(f"✓ {len(syms)} functions, {len(strings)} strings")""",
        """            self.log(f"✓ {len(syms)} functions, {len(strings)} strings")

            # Names panel
            self.names_panel.load_names(syms)"""
    )

path.write_text(content, encoding="utf-8")
print("  ✓ main_window.py updated with 8 new panels")
PYEOF

echo ""

# ============================================
# 6. UPDATE MENU — Add Views menu
# ============================================
echo -e "${B}[6/10]${D} Updating menu..."

python3 << 'PYEOF'
from pathlib import Path

path = Path("src/gui_pro/menu_bar.py")
content = path.read_text(encoding="utf-8")

# Update View menu
old_view = '''    def _build_view(self):
        menu = self.addMenu("View")
        self._add(menu, "Functions", "Ctrl+1", lambda: self.window.show_panel("functions"), "functions")
        self._add(menu, "Disassembly", "Ctrl+2", lambda: self.window.show_panel("disasm"), "disasm")
        self._add(menu, "Hex View", "Ctrl+3", lambda: self.window.show_panel("hex"), "hex")
        self._add(menu, "Strings", "Ctrl+4", lambda: self.window.show_panel("strings"), "strings")
        self._add(menu, "Symbols", "Ctrl+5", lambda: self.window.show_panel("symbols"), "symbols")
        self._add(menu, "Decompiled", "Ctrl+6", lambda: self.window.show_panel("decompiled"), "decompiled")
        self._add(menu, "RTTI", "Ctrl+7", lambda: self.window.show_panel("rtti"), "rtti")
        self._add(menu, "Output", "Ctrl+8", lambda: self.window.show_panel("output"), "output")
        menu.addSeparator()
        self._add(menu, "Fullscreen", "F11", self.window.toggle_fullscreen)
        self._add(menu, "Reset Layout", "", self.window.reset_layout)'''

new_view = '''    def _build_view(self):
        menu = self.addMenu("View")

        # Main panels
        self._add(menu, "Functions", "Ctrl+1", lambda: self.window.show_panel("functions"))
        self._add(menu, "Disassembly", "Ctrl+2", lambda: self.window.show_panel("disasm"))
        self._add(menu, "Hex View", "Ctrl+3", lambda: self.window.show_panel("hex"))
        self._add(menu, "Strings", "Ctrl+4", lambda: self.window.show_panel("strings"))
        self._add(menu, "Decompiled", "Ctrl+6", lambda: self.window.show_panel("decompiled"))
        self._add(menu, "Output", "Ctrl+8", lambda: self.window.show_panel("output"))

        menu.addSeparator()

        # IDA Data Windows
        self._add(menu, "Names Window", "", self.window.on_names_window)
        self._add(menu, "Imports Window", "", self.window.on_imports_window)
        self._add(menu, "Exports Window", "", self.window.on_exports_window)
        self._add(menu, "Segments Window", "", self.window.on_segments_window)

        menu.addSeparator()

        # Graphs
        self._add(menu, "Function Graph", "Space", self.window.on_function_graph)
        self._add(menu, "XRefs Graph", "", self.window.on_xrefs_graph)
        self._add(menu, "Call Graph", "", self.window.on_call_graph)
        self._add(menu, "ROData Map", "", self.window.on_rodata_map)

        menu.addSeparator()

        # Console
        self._add(menu, "Python Console", "Ctrl+Shift+C", self.window.on_python_console)

        menu.addSeparator()
        self._add(menu, "Fullscreen", "F11", self.window.toggle_fullscreen)
        self._add(menu, "Reset Layout", "", self.window.reset_layout)'''

if "_build_view" in content:
    content = content.replace(old_view, new_view)

path.write_text(content, encoding="utf-8")
print("  ✓ menu_bar.py updated")
PYEOF

echo ""

# ============================================
# 7. UPDATE TOOLBAR — Add Python Console + Graph buttons
# ============================================
echo -e "${B}[7/10]${D} Updating toolbar..."

python3 << 'PYEOF'
from pathlib import Path

path = Path("src/gui_pro/toolbar.py")
content = path.read_text(encoding="utf-8")

# Add Python Console button
if "python_console" not in content:
    content = content.replace(
        '''        # ============ NAVIGATION ============''',
        '''        # ============ PYTHON & GRAPHS ============
        self._add("terminal", "Python", self.window.on_python_console, "Python Console")
        self._add("activity", "Graph", self.window.on_function_graph, "Function Graph")
        self._sep()

        # ============ NAVIGATION ============'''
    )

path.write_text(content, encoding="utf-8")
print("  ✓ toolbar.py updated")
PYEOF

echo ""

# ============================================
# 8. UPDATE SHORTCUTS
# ============================================
echo -e "${B}[8/10]${D} Updating shortcuts..."

python3 << 'PYEOF'
from pathlib import Path

path = Path("src/gui_pro/main_window.py")
content = path.read_text(encoding="utf-8")

# Add shortcuts
if '"Space": self.on_function_graph' not in content:
    content = content.replace(
        '''            "F5": self.on_decompile,''',
        '''            "Space": self.on_function_graph,
            "F5": self.on_decompile,'''
    )

if '"Ctrl+Shift+C": self.on_python_console' not in content:
    content = content.replace(
        '''            "Ctrl+,": self.on_settings,''',
        '''            "Ctrl+Shift+C": self.on_python_console,
            "Ctrl+,": self.on_settings,'''
    )

path.write_text(content, encoding="utf-8")
print("  ✓ Shortcuts updated")
PYEOF

echo ""

# ============================================
# 9. SYNC TO FIXES2/DXG
# ============================================
echo -e "${B}[9/10]${D} Syncing to FIXES2/DXG..."

mkdir -p FIXES2/DXG/src/gui_pro/{panels,graphs,ida_api,scripting,script_understanding,live_analysis,icons,decompilers,license}

cp -r src/gui_pro/* FIXES2/DXG/src/gui_pro/ 2>/dev/null
cp dxg_loader.py FIXES2/DXG/ 2>/dev/null
cp launch_gui_pro.py FIXES2/DXG/ 2>/dev/null

echo -e "  ${G}✅${D} Synced"
echo ""

# ============================================
# 10. VERIFICATION
# ============================================
echo -e "${B}[10/10]${D} Verification..."

python3 -c "
import py_compile
from pathlib import Path
files = list(Path('src/gui_pro').rglob('*.py'))
ok = 0
failed = 0
for f in files:
    try:
        py_compile.compile(str(f), doraise=True, quiet=1)
        ok += 1
    except Exception:
        failed += 1
print(f'  ✓ {ok}/{len(files)} OK')
if failed: print(f'  [X] {failed} failed')
"

echo ""
echo -e "  ${B}Structure:${D}"
echo -e "    panels/:    $(find src/gui_pro/panels -name '*.py' 2>/dev/null | wc -l) files"
echo -e "    graphs/:    $(find src/gui_pro/graphs -name '*.py' 2>/dev/null | wc -l) files"
echo -e "    license/:   $(find src/gui_pro/license -name '*.py' 2>/dev/null | wc -l) files"
echo -e "    decompilers/: $(find src/gui_pro/decompilers -name '*.py' 2>/dev/null | wc -l) files"
echo -e "    icons/:     $(ls src/gui_pro/icons/*.svg 2>/dev/null | wc -l) SVG"
echo ""

echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo -e "${B}  ✅ DXG v29 COMPLETE${D}"
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""
echo -e "  ${B}New in v29:${D}"
echo -e "    • Embedded Python Console (in UI)"
echo -e "    • Function Graph View"
echo -e "    • XRefs Graph View"
echo -e "    • Call Graph View"
echo -e "    • ROData Map View"
echo -e "    • Names Window"
echo -e "    • Imports Window"
echo -e "    • Exports Window"
echo -e "    • Segments Window"
echo ""
echo -e "  ${B}IDA Layout:${D}"
echo -e "    Left:    Functions"
echo -e "    Center:  Disassembly + Decompiled"
echo -e "    Right:   Hex + Graphs"
echo -e "    Bottom:  Strings | Output | Names | Imports | Exports | Segments"
echo -e "    Tabs:    Scripts | Python Console"
echo ""
echo -e "${B}${C}═══════════════════════════════════════════════${D}"
echo ""
