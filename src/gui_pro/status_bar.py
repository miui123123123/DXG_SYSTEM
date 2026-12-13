"""
Status Bar - IDA Pro style
"""
from PySide6.QtWidgets import QStatusBar, QLabel, QWidget, QHBoxLayout
from PySide6.QtCore import QTimer
from PySide6.QtGui import QFont


class DXGStatusBar(QStatusBar):
    """IDA Pro-style status bar"""

    def __init__(self, parent_window):
        super().__init__(parent_window)
        self.window = parent_window

        self.setStyleSheet("""
            QStatusBar {
                background-color: #007acc;
                color: white;
                padding: 3px 10px;
            }
            QStatusBar QLabel {
                color: white;
                padding: 0 10px;
            }
        """)

        self._build()
        self._start_timer()

    def _build(self):
        font = QFont("Consolas", 9)

        # Left: status
        self.status_label = QLabel("Ready")
        self.status_label.setFont(font)
        self.addWidget(self.status_label)

        # Right: metrics
        self.target_label = QLabel("◌ No target")
        self.target_label.setFont(font)
        self.addPermanentWidget(self.target_label)

        self.pid_label = QLabel("PID: -")
        self.pid_label.setFont(font)
        self.addPermanentWidget(self.pid_label)

        self.stats_label = QLabel("Sym: 0 | Hooks: 0")
        self.stats_label.setFont(font)
        self.addPermanentWidget(self.stats_label)

    def _start_timer(self):
        self.timer = QTimer()
        self.timer.timeout.connect(self._update)
        self.timer.start(1500)

    def _update(self):
        try:
            dxg = self.window.dxg

            # Target
            name = getattr(dxg, "proc_name", None)
            if name:
                self.target_label.setText(f"● {name}")
            else:
                self.target_label.setText("◌ No target")

            # PID
            pid = getattr(dxg, "pid", None)
            self.pid_label.setText(f"PID: {pid or '-'}")

            # Stats
            syms = len(getattr(dxg, "symbols", []))
            hooks = len(getattr(dxg, "hook_events", []))
            self.stats_label.setText(f"Sym: {syms} | Hooks: {hooks}")

        except Exception:
            pass

    def set_status(self, msg):
        self.status_label.setText(str(msg))
