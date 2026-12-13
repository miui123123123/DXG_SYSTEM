"""
Import Dialog - Import extensions from IDA Pro / Ghidra / Binary Ninja
"""
import os
import shutil
from pathlib import Path

from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QTabWidget, QWidget,
    QLabel, QPushButton, QFileDialog, QListWidget, QListWidgetItem,
    QMessageBox, QGroupBox, QFormLayout, QLineEdit, QTextEdit,
    QProgressBar, QCheckBox
)
from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QIcon

from .extension_loader import ExtensionLoader, ROOT

try:
    from .icons_helper import load_icon
except ImportError:
    def load_icon(name, size=16):
        return QIcon()


class ImportDialog(QDialog):
    """Import extensions from other tools"""

    def __init__(self, parent_window=None):
        super().__init__(parent_window)
        self.window = parent_window
        self.setWindowTitle("Import Extensions")
        self.resize(850, 600)

        if parent_window:
            self.setStyleSheet(parent_window.styleSheet())

        self.loader = ExtensionLoader(parent_window.dxg if parent_window else None)

        self._build()

    def _build(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(10, 10, 10, 10)

        # Title
        title = QLabel("Import Extensions")
        title.setFont(QFont("Segoe UI", 14, QFont.Bold))
        title.setStyleSheet("color: #4ec9b0; padding: 5px;")
        layout.addWidget(title)

        # Info
        info = QLabel(
            "استيراد Extensions من IDA Pro 9.4, Ghidra, Binary Ninja, Cutter.\n"
            "يتم توفير API شيم للأدوات الخارجية حتى تعمل السكربتات."
        )
        info.setStyleSheet(
            "background-color: #1e3a1e; color: #dcdcaa; "
            "padding: 8px; border-radius: 4px;"
        )
        info.setWordWrap(True)
        layout.addWidget(info)

        # Tabs per source
        tabs = QTabWidget()
        layout.addWidget(tabs)

        # IDA Tab
        self.ida_tab = self._make_source_tab("ida", "IDA Pro 9.4", ".py")
        tabs.addTab(self.ida_tab, "IDA Pro 9.4")

        # Ghidra Tab
        self.ghidra_tab = self._make_source_tab("ghidra", "Ghidra", ".py / .java")
        tabs.addTab(self.ghidra_tab, "Ghidra")

        # Binja Tab
        self.binja_tab = self._make_source_tab("binja", "Binary Ninja", ".py")
        tabs.addTab(self.binja_tab, "Binary Ninja")

        # Cutter Tab
        self.cutter_tab = self._make_source_tab("cutter", "Cutter / radare2", ".py")
        tabs.addTab(self.cutter_tab, "Cutter")

        # Custom Tab
        self.custom_tab = self._make_custom_tab()
        tabs.addTab(self.custom_tab, "Custom")

        # Bottom buttons
        bottom = QHBoxLayout()
        bottom.addStretch()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.clicked.connect(self.reject)
        bottom.addWidget(cancel_btn)

        import_btn = QPushButton("Import Selected")
        import_btn.setStyleSheet("""
            QPushButton {
                background-color: #0e639c;
                color: white;
                padding: 8px 20px;
            }
            QPushButton:hover {
                background-color: #1177bb;
            }
        """)
        import_btn.clicked.connect(self._do_import)
        bottom.addWidget(import_btn)

        layout.addLayout(bottom)

    def _make_source_tab(self, source_name, display_name, extensions):
        """Create a tab for one source"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(10, 10, 10, 10)

        # Info
        info = QLabel(
            f"استيراد Extensions من {display_name}\n"
            f"الصيغ المدعومة: {extensions}\n\n"
            f"المسار: app/extensions/{source_name}/"
        )
        info.setStyleSheet("color: #858585; padding: 5px;")
        info.setWordWrap(True)
        layout.addWidget(info)

        # Installed list
        installed_group = QGroupBox(f"Installed ({display_name})")
        installed_layout = QVBoxLayout(installed_group)

        installed_list = QListWidget()
        installed_list.setStyleSheet("""
            QListWidget {
                background-color: #252526;
                color: #d4d4d4;
                font-family: Consolas;
                border: 1px solid #3e3e42;
            }
        """)

        # Populate
        ext_dir = ROOT / "app" / "extensions" / source_name
        ext_dir.mkdir(parents=True, exist_ok=True)

        for f in ext_dir.glob("*"):
            if f.suffix in (".py", ".java", ".dll"):
                item = QListWidgetItem(f"✓ {f.name}")
                item.setForeground(Qt.green)
                installed_list.addItem(item)

        if installed_list.count() == 0:
            empty = QListWidgetItem("(no extensions installed)")
            empty.setForeground(Qt.gray)
            installed_list.addItem(empty)

        installed_layout.addWidget(installed_list)
        layout.addWidget(installed_group)

        # Install buttons
        btn_layout = QHBoxLayout()

        add_file_btn = QPushButton("Import File(s)...")
        add_file_btn.clicked.connect(
            lambda: self._import_files(source_name)
        )
        btn_layout.addWidget(add_file_btn)

        add_dir_btn = QPushButton("Import Folder...")
        add_dir_btn.clicked.connect(
            lambda: self._import_folder(source_name)
        )
        btn_layout.addWidget(add_dir_btn)

        btn_layout.addStretch()
        layout.addLayout(btn_layout)

        return tab

    def _make_custom_tab(self):
        """Custom import tab"""
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(10, 10, 10, 10)

        info = QLabel(
            "استيراد Extension من أي مصدر\n"
            "يتم فحص الكود وتشغيله مع API shim المناسب."
        )
        info.setStyleSheet("color: #858585; padding: 5px;")
        info.setWordWrap(True)
        layout.addWidget(info)

        # Path input
        path_layout = QHBoxLayout()
        path_layout.addWidget(QLabel("File path:"))

        self.custom_path = QLineEdit()
        self.custom_path.setPlaceholderText("Path to .py or .java file")
        path_layout.addWidget(self.custom_path)

        browse_btn = QPushButton("Browse...")
        browse_btn.clicked.connect(self._browse_custom)
        path_layout.addWidget(browse_btn)

        layout.addLayout(path_layout)

        # Preview
        preview_label = QLabel("Preview:")
        layout.addWidget(preview_label)

        self.preview = QTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setStyleSheet("""
            QTextEdit {
                background-color: #1e1e1e;
                color: #d4d4d4;
                font-family: Consolas;
                border: 1px solid #3e3e42;
            }
        """)
        layout.addWidget(self.preview)

        # Import button
        btn = QPushButton("Import to 'external' Folder")
        btn.clicked.connect(self._import_custom)
        layout.addWidget(btn)

        # Connect path change
        self.custom_path.textChanged.connect(self._preview_custom)

        return tab

    def _browse_custom(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Select Extension",
            "", "Extensions (*.py *.java);;All Files (*)"
        )
        if path:
            self.custom_path.setText(path)

    def _preview_custom(self):
        """Preview file content"""
        path = self.custom_path.text().strip()
        if not path or not Path(path).exists():
            self.preview.clear()
            return

        try:
            content = Path(path).read_text(encoding="utf-8", errors="ignore")
            self.preview.setPlainText(content[:5000])
        except Exception as e:
            self.preview.setPlainText(f"Error: {e}")

    def _import_custom(self):
        """Import custom file"""
        path = self.custom_path.text().strip()
        if not path or not Path(path).exists():
            QMessageBox.warning(self, "Error", "Invalid path")
            return

        try:
            dest_dir = ROOT / "app" / "extensions" / "external"
            dest_dir.mkdir(parents=True, exist_ok=True)

            src = Path(path)
            dest = dest_dir / src.name
            shutil.copy(src, dest)

            QMessageBox.information(self, "Imported",
                f"✓ Imported: {src.name}\n"
                f"→ {dest}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def _import_files(self, source_name):
        """Import files to a source folder"""
        paths, _ = QFileDialog.getOpenFileNames(
            self, f"Import {source_name} Extensions",
            "", "Extensions (*.py *.java *.dll);;All Files (*)"
        )

        if not paths:
            return

        dest_dir = ROOT / "app" / "extensions" / source_name
        dest_dir.mkdir(parents=True, exist_ok=True)

        imported = 0
        for p in paths:
            try:
                src = Path(p)
                dest = dest_dir / src.name
                shutil.copy(src, dest)
                imported += 1
            except Exception as e:
                QMessageBox.warning(self, "Warning", f"{src.name}: {e}")

        if imported > 0:
            QMessageBox.information(self, "Imported",
                f"✓ Imported {imported} file(s)\n"
                f"→ {dest_dir}")

    def _import_folder(self, source_name):
        """Import folder"""
        folder = QFileDialog.getExistingDirectory(
            self, f"Import {source_name} Folder"
        )

        if not folder:
            return

        dest_dir = ROOT / "app" / "extensions" / source_name
        dest_dir.mkdir(parents=True, exist_ok=True)

        imported = 0
        for f in Path(folder).rglob("*.py"):
            try:
                dest = dest_dir / f.name
                shutil.copy(f, dest)
                imported += 1
            except Exception as e:
                pass

        QMessageBox.information(self, "Imported",
            f"✓ Imported {imported} Python file(s)\n"
            f"→ {dest_dir}")

    def _do_import(self):
        """Process all imports"""
        QMessageBox.information(self, "Import",
            "Files imported to:\n"
            "app/extensions/ida/\n"
            "app/extensions/ghidra/\n"
            "app/extensions/binja/\n"
            "app/extensions/cutter/\n"
            "app/extensions/external/\n\n"
            "Restart DXG to load them.")
        self.accept()
