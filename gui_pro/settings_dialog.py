"""
Settings Dialog - IDA Pro style
"""
import json
from pathlib import Path

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QLabel, QLineEdit, QCheckBox, QComboBox, QSpinBox,
    QPushButton, QFormLayout, QGroupBox, QTextEdit, QListWidget,
    QListWidgetItem, QMessageBox, QFileDialog, QSlider
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon

try:
    from .icons_helper import load_icon
except ImportError:
    def load_icon(name, size=16):
        return QIcon()


class SettingsDialog(QDialog):
    """Complete settings dialog with tabs"""

    def __init__(self, parent_window=None):
        super().__init__(parent_window)
        self.window = parent_window
        self.setWindowTitle("DXG Settings")
        self.resize(750, 550)
        self.setStyleSheet(parent_window.styleSheet() if parent_window else "")

        # Load settings
        self.settings = self._load_settings()

        self._build()

    def _load_settings(self):
        """Load settings from app/config/settings.json"""
        from pathlib import Path
        settings_file = Path(__file__).resolve().parent.parent.parent / "app" / "config" / "settings.json"

        if settings_file.exists():
            try:
                return json.loads(settings_file.read_text(encoding="utf-8"))
            except Exception:
                pass

        return {
            "theme": "ida_dark",
            "language": "en",
            "show_toolbar": True,
            "show_status_bar": True,
            "show_command_bar": True,
            "font_size": 10,
            "auto_save": True,
            "auto_save_interval": 60,
            "confirm_before_inject": True,
            "confirm_before_patch": True,
            "warn_online_games": True,
            "log_level": "info",
        }

    def _save_settings(self):
        """Save settings"""
        from pathlib import Path
        settings_file = Path(__file__).resolve().parent.parent.parent / "app" / "config" / "settings.json"
        settings_file.parent.mkdir(parents=True, exist_ok=True)
        settings_file.write_text(
            json.dumps(self.settings, indent=2),
            encoding="utf-8"
        )

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        # Title
        title = QLabel("DXG Settings")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setStyleSheet("color: #4ec9b0; padding: 5px;")
        layout.addWidget(title)

        # Tabs
        self.tabs = QTabWidget()
        layout.addWidget(self.tabs)

        self._build_general_tab()
        self._build_appearance_tab()
        self._build_analysis_tab()
        self._build_frida_tab()
        self._build_safety_tab()

        # Buttons
        btn_layout = QHBoxLayout()

        reset_btn = QPushButton("Reset to Defaults")
        reset_btn.clicked.connect(self._reset)
        btn_layout.addWidget(reset_btn)

        btn_layout.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)

        save_btn = QPushButton("Save")
        save_btn.setDefault(True)
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c;
                color: white;
                padding: 6px 20px;
            }
            QPushButton:hover {
                background-color: #1177bb;
            }
        """)
        save_btn.clicked.connect(self._save)
        btn_layout.addWidget(save_btn)

        layout.addLayout(btn_layout)

    # ============================================
    # GENERAL TAB
    # ============================================
    def _build_general_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Language
        self.language_combo = QComboBox()
        self.language_combo.addItems(["English", "العربية", "Français", "Deutsch"])
        idx = {"en": 0, "ar": 1, "fr": 2, "de": 3}.get(self.settings.get("language", "en"), 0)
        self.language_combo.setCurrentIndex(idx)
        layout.addRow("Language:", self.language_combo)

        # Session
        self.auto_save_check = QCheckBox("Auto-save session")
        self.auto_save_check.setChecked(self.settings.get("auto_save", True))
        layout.addRow("", self.auto_save_check)

        self.auto_save_spin = QSpinBox()
        self.auto_save_spin.setRange(10, 600)
        self.auto_save_spin.setValue(self.settings.get("auto_save_interval", 60))
        self.auto_save_spin.setSuffix(" seconds")
        layout.addRow("Auto-save interval:", self.auto_save_spin)

        # Output
        output_group = QGroupBox("Output")
        output_layout = QFormLayout(output_group)

        self.save_hex_check = QCheckBox("Save hex dumps")
        self.save_hex_check.setChecked(self.settings.get("save_hex", True))
        output_layout.addRow("", self.save_hex_check)

        self.save_decompiled_check = QCheckBox("Save decompiled source")
        self.save_decompiled_check.setChecked(self.settings.get("save_decompiled", True))
        output_layout.addRow("", self.save_decompiled_check)

        self.save_asm_check = QCheckBox("Save disassembly")
        self.save_asm_check.setChecked(self.settings.get("save_asm", True))
        output_layout.addRow("", self.save_asm_check)

        layout.addRow(output_group)

        self.tabs.addTab(tab, "General")

    # ============================================
    # APPEARANCE TAB
    # ============================================
    def _build_appearance_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Theme
        self.theme_combo = QComboBox()
        self.theme_combo.addItems([
            "IDA Pro Dark",
            "IDA Pro Light",
            "Matrix Green",
            "Cyberpunk Pink"
        ])
        theme_map = {
            "ida_dark": 0,
            "ida_light": 1,
            "matrix": 2,
            "cyberpunk": 3,
        }
        self.theme_combo.setCurrentIndex(
            theme_map.get(self.settings.get("theme", "ida_dark"), 0)
        )
        layout.addRow("Theme:", self.theme_combo)

        # Font
        self.font_combo = QComboBox()
        self.font_combo.addItems(["Consolas", "Courier New", "Monaco", "Source Code Pro"])
        layout.addRow("Code Font:", self.font_combo)

        # Font size
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(8, 24)
        self.font_size_spin.setValue(self.settings.get("font_size", 10))
        self.font_size_spin.setSuffix(" pt")
        layout.addRow("Font Size:", self.font_size_spin)

        # UI elements
        ui_group = QGroupBox("UI Elements")
        ui_layout = QVBoxLayout(ui_group)

        self.show_toolbar_check = QCheckBox("Show toolbar")
        self.show_toolbar_check.setChecked(self.settings.get("show_toolbar", True))
        ui_layout.addWidget(self.show_toolbar_check)

        self.show_status_check = QCheckBox("Show status bar")
        self.show_status_check.setChecked(self.settings.get("show_status_bar", True))
        ui_layout.addWidget(self.show_status_check)

        self.show_command_check = QCheckBox("Show command bar")
        self.show_command_check.setChecked(self.settings.get("show_command_bar", True))
        ui_layout.addWidget(self.show_command_check)

        self.show_navbar_check = QCheckBox("Show navigation bar")
        self.show_navbar_check.setChecked(self.settings.get("show_nav_bar", True))
        ui_layout.addWidget(self.show_navbar_check)

        layout.addRow(ui_group)

        self.tabs.addTab(tab, "Appearance")

    # ============================================
    # ANALYSIS TAB
    # ============================================
    def _build_analysis_tab(self):
        tab = QWidget()
        layout = QFormLayout(tab)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Auto-scan
        self.auto_scan_check = QCheckBox("Auto-scan on attach")
        self.auto_scan_check.setChecked(self.settings.get("auto_scan", True))
        layout.addRow("", self.auto_scan_check)

        self.auto_rtti_check = QCheckBox("Auto-extract RTTI")
        self.auto_rtti_check.setChecked(self.settings.get("auto_rtti", True))
        layout.addRow("", self.auto_rtti_check)

        self.auto_names_check = QCheckBox("Auto-extract real names")
        self.auto_names_check.setChecked(self.settings.get("auto_names", True))
        layout.addRow("", self.auto_names_check)

        # Limits
        self.max_regions_spin = QSpinBox()
        self.max_regions_spin.setRange(50, 1000)
        self.max_regions_spin.setValue(self.settings.get("max_regions", 200))
        layout.addRow("Max regions to scan:", self.max_regions_spin)

        self.max_region_size_spin = QSpinBox()
        self.max_region_size_spin.setRange(1, 1024)
        self.max_region_size_spin.setValue(self.settings.get("max_region_mb", 64))
        self.max_region_size_spin.setSuffix(" MB")
        layout.addRow("Max region size:", self.max_region_size_spin)

        # Decompiler
        decomp_group = QGroupBox("Decompiler")
        decomp_layout = QFormLayout(decomp_group)

        self.prefer_combo = QComboBox()
        self.prefer_combo.addItems(["Ghidra", "RetDec", "Fusion"])
        decomp_layout.addRow("Preferred:", self.prefer_combo)

        self.auto_clean_check = QCheckBox("Auto-clean source")
        self.auto_clean_check.setChecked(True)
        decomp_layout.addRow("", self.auto_clean_check)

        layout.addRow(decomp_group)

        self.tabs.addTab(tab, "Analysis")

    # ============================================
    # FRIDA TAB
    # ============================================
    def _build_frida_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(15, 15, 15, 15)

        # Server
        server_group = QGroupBox("Frida Server")
        server_layout = QFormLayout(server_group)

        self.frida_path_edit = QLineEdit()
        self.frida_path_edit.setText("app/frida/frida-server.exe")
        self.frida_path_edit.setReadOnly(True)
        server_layout.addRow("Server path:", self.frida_path_edit)

        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self._browse_frida)
        server_layout.addRow("", browse_btn)

        self.auto_start_frida_check = QCheckBox("Auto-start Frida on attach")
        self.auto_start_frida_check.setChecked(True)
        server_layout.addRow("", self.auto_start_frida_check)

        layout.addWidget(server_group)

        # Hooks
        hooks_group = QGroupBox("Default Hooks")
        hooks_layout = QVBoxLayout(hooks_group)

        for name, default in [
            ("Source Extractor", True),
            ("API Tracer", True),
            ("Click Logger", False),
            ("Crypto Hook", False),
            ("Network Hook", False),
            ("Anti-Debug Bypass", True),
        ]:
            cb = QCheckBox(name)
            cb.setChecked(default)
            hooks_layout.addWidget(cb)

        layout.addWidget(hooks_group)

        layout.addStretch()

        self.tabs.addTab(tab, "Frida")

    # ============================================
    # SAFETY TAB
    # ============================================
    def _build_safety_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        # Warning
        warning = QLabel(
            "⚠ SAFETY\n\n"
            "These settings protect against accidental damage\n"
            "to running games and system."
        )
        warning.setStyleSheet(
            "background-color: #3e2d1e; color: #ffa500; "
            "padding: 10px; border: 1px solid #ffa500; border-radius: 4px;"
        )
        warning.setWordWrap(True)
        layout.addWidget(warning)

        # Confirms
        self.confirm_inject_check = QCheckBox("Confirm before code injection")
        self.confirm_inject_check.setChecked(self.settings.get("confirm_before_inject", True))
        layout.addWidget(self.confirm_inject_check)

        self.confirm_patch_check = QCheckBox("Confirm before memory patch")
        self.confirm_patch_check.setChecked(self.settings.get("confirm_before_patch", True))
        layout.addWidget(self.confirm_patch_check)

        self.backup_patch_check = QCheckBox("Backup before patch")
        self.backup_patch_check.setChecked(True)
        layout.addWidget(self.backup_patch_check)

        self.warn_online_check = QCheckBox("Warn about online games")
        self.warn_online_check.setChecked(self.settings.get("warn_online_games", True))
        layout.addWidget(self.warn_online_check)

        # Logging
        log_group = QGroupBox("Logging")
        log_layout = QFormLayout(log_group)

        self.log_level_combo = QComboBox()
        self.log_level_combo.addItems(["debug", "info", "warning", "error"])
        log_layout.addRow("Log level:", self.log_level_combo)

        self.log_to_file_check = QCheckBox("Log to file")
        self.log_to_file_check.setChecked(True)
        log_layout.addRow("", self.log_to_file_check)

        layout.addWidget(log_group)

        layout.addStretch()

        self.tabs.addTab(tab, "Safety")

    # ============================================
    # ACTIONS
    # ============================================
    def _browse_frida(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select frida-server",
            "", "Executables (*.exe);;All Files (*)"
        )
        if path:
            self.frida_path_edit.setText(path)

    def _save(self):
        # Collect settings
        self.settings["language"] = ["en", "ar", "fr", "de"][self.language_combo.currentIndex()]
        self.settings["auto_save"] = self.auto_save_check.isChecked()
        self.settings["auto_save_interval"] = self.auto_save_spin.value()
        self.settings["theme"] = ["ida_dark", "ida_light", "matrix", "cyberpunk"][self.theme_combo.currentIndex()]
        self.settings["font_size"] = self.font_size_spin.value()
        self.settings["show_toolbar"] = self.show_toolbar_check.isChecked()
        self.settings["show_status_bar"] = self.show_status_check.isChecked()
        self.settings["show_command_bar"] = self.show_command_check.isChecked()
        self.settings["show_nav_bar"] = self.show_navbar_check.isChecked()
        self.settings["confirm_before_inject"] = self.confirm_inject_check.isChecked()
        self.settings["confirm_before_patch"] = self.confirm_patch_check.isChecked()
        self.settings["warn_online_games"] = self.warn_online_check.isChecked()

        # Save
        self._save_settings()

        QMessageBox.information(self, "Saved", "Settings saved successfully.\n\nSome changes may require restart.")
        self.accept()

    def _reset(self):
        reply = QMessageBox.question(
            self, "Reset",
            "Reset all settings to defaults?",
            QMessageBox.Yes | QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.settings = {
                "theme": "ida_dark",
                "language": "en",
                "show_toolbar": True,
                "show_status_bar": True,
                "show_command_bar": True,
                "font_size": 10,
                "auto_save": True,
                "auto_save_interval": 60,
            }
            self._save_settings()
            self.accept()
