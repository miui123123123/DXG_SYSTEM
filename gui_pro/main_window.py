"""
DXG Main Window - IDA Pro Style
Full Featured - AutoRecorder + Desktop Export + RTTI Linking
"""
import sys
import os
import threading
import time
import json
from pathlib import Path
from datetime import datetime

from PySide6.QtWidgets import (
    QMainWindow, QDockWidget, QWidget, QVBoxLayout, QHBoxLayout,
    QApplication, QMessageBox, QFileDialog, QInputDialog,
    QLabel, QSizePolicy
)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QAction, QKeySequence, QShortcut

# ============================================
# CORE
# ============================================
from .theme import get_stylesheet, Colors
from .menu_bar import DXGMenuBar
from .toolbar import DXGToolBar
from .status_bar import DXGStatusBar
from .command_bar import DXGCommandBar

# Panels
from .panels.functions_panel import FunctionsPanel
from .panels.disasm_panel import DisasmPanel
from .panels.hex_panel import HexPanel
from .panels.strings_panel import StringsPanel
from .panels.decompiled_panel import DecompiledPanel
from .panels.output_panel import OutputPanel
from .panels.navigation_bar import NavigationBar
from .panels.script_panel import ScriptPanel

# ============================================
# OPTIONAL DIALOGS
# ============================================
try:
    from .settings_dialog import SettingsDialog
except ImportError:
    SettingsDialog = None

try:
    from .plugins_dialog import PluginsDialog
except ImportError:
    PluginsDialog = None

try:
    from .import_dialog import ImportDialog
except ImportError:
    ImportDialog = None

# ============================================
# ULTIMATE v35 (SAFE)
# ============================================
try:
    from .ultimate.ai_namer import AINamer
except ImportError:
    AINamer = None

try:
    from .ultimate.session_replay import SessionReplay, PerformanceProfiler
except ImportError:
    SessionReplay = None
    PerformanceProfiler = None

try:
    from .ultimate.asset_extractor import AssetExtractor, StringDecryptor
except ImportError:
    AssetExtractor = None
    StringDecryptor = None

try:
    from .ultimate.key_extractor import KeyExtractor, SaveGameEditor, MemoryStreamer
except ImportError:
    KeyExtractor = None
    SaveGameEditor = None
    MemoryStreamer = None

try:
    from .ultimate.anti_protection import AntiProtection
except ImportError:
    AntiProtection = None

# ============================================
# DECOMPILER
# ============================================
try:
    from .decompilers.native import NativeDecompiler, DecompilerManager
except ImportError:
    NativeDecompiler = None
    DecompilerManager = None

# ============================================
# AUTO RECORDER (Desktop Export)
# ============================================
try:
    from .auto.auto_recorder import AutoRecorder
except ImportError:
    AutoRecorder = None

# ============================================
# AUTO-GENERATED IMPORTS
# ============================================
try:
    from advanced.auto_docs import AutoDocs
except ImportError:
    pass

try:
    from advanced.binary_diff import BinaryDiff
except ImportError:
    pass

try:
    from advanced.call_graph import CallGraph
except ImportError:
    pass

try:
    from advanced.debugger import DebugState, BreakpointType, Debugger
except ImportError:
    pass

try:
    from advanced.decompiler_pro import DecompilerPro
except ImportError:
    pass

try:
    from advanced.entropy_analyzer import EntropyAnalyzer
except ImportError:
    pass

try:
    from advanced.exploit_builder import ExploitBuilder
except ImportError:
    pass

try:
    from advanced.extension_store import ExtensionStore
except ImportError:
    pass

try:
    from advanced.ghidra_embed import GhidraEmbed
except ImportError:
    pass

try:
    from advanced.kernel_reader import KernelReader
except ImportError:
    pass

try:
    from advanced.lazy_loader import LazyLoader
except ImportError:
    pass

try:
    from advanced.live_graph import LiveGraph
except ImportError:
    pass

try:
    from advanced.patch_manager import PatchManager
except ImportError:
    pass

try:
    from advanced.pattern_ai import PatternAI
except ImportError:
    pass

try:
    from advanced.remote_debug import RemoteDebugServer, RemoteDebugClient
except ImportError:
    pass

try:
    from advanced.script_ide import ScriptIDE
except ImportError:
    pass

try:
    from advanced.session_sync import SessionSync
except ImportError:
    pass

try:
    from advanced.shellcode_gen import ShellcodeGen
except ImportError:
    pass

try:
    from advanced.stealth_mode import StealthMode
except ImportError:
    pass

try:
    from advanced.type_recovery import TypeRecovery
except ImportError:
    pass

try:
    from core.ai_engine import AIEngine
except ImportError:
    pass

try:
    from core.anti_analysis import AntiAnalysis
except ImportError:
    pass

try:
    from core.api_monitor import APIMonitor
except ImportError:
    pass

try:
    from core.bindiff_bridge import BinDiffBridge
except ImportError:
    pass

try:
    from core.breakpoints import BPType, Breakpoint, BreakpointManager
except ImportError:
    pass

try:
    from core.call_tree import CallTreeNode, CallTreeBuilder
except ImportError:
    pass

try:
    from core.code_cleaner import CodeCleaner
except ImportError:
    pass

try:
    from core.code_injector import CodeInjector
except ImportError:
    pass

try:
    from core.decompiler import Decompiler
except ImportError:
    pass

try:
    from core.decompiler_fusion import DecompilerFusion
except ImportError:
    pass

try:
    from core.deep_extractor import DeepExtractor
except ImportError:
    pass

try:
    from core.deep_search import DeepSearch
except ImportError:
    pass

try:
    from core.diff_engine import DiffEngine
except ImportError:
    pass

try:
    from core.disasm import Disassembler
except ImportError:
    pass

try:
    from core.dll_analyzer import DLLAnalyzer
except ImportError:
    pass

try:
    from core.emulator import Emulator
except ImportError:
    pass

try:
    from core.exe_analyzer import EXEAnalyzer
except ImportError:
    pass

try:
    from core.extension_system import ExtensionSystem
except ImportError:
    pass

try:
    from core.flirt_matcher import FLIRTMatcher
except ImportError:
    pass

try:
    from core.frida_engine import FridaEngine
except ImportError:
    pass

try:
    from core.frida_orchestrator import FridaOrchestrator
except ImportError:
    pass

try:
    from core.function_binder import FunctionBinder
except ImportError:
    pass

try:
    from core.function_enumerator import FunctionEnumerator
except ImportError:
    pass

try:
    from core.game_manager import GameManager
except ImportError:
    pass

try:
    from core.ghidra_bridge import GhidraBridge
except ImportError:
    pass

try:
    from core.graph_view import GraphView
except ImportError:
    pass

try:
    from core.hex_viewer import HexViewer
except ImportError:
    pass

try:
    from core.hlil_view import HLILView
except ImportError:
    pass

try:
    from core.hotkeys import HotkeyManager
except ImportError:
    pass

try:
    from core.injection_engine import InjectionEngine
except ImportError:
    pass

try:
    from core.injector import Injector
except ImportError:
    pass

try:
    from core.launcher import GameLauncher
except ImportError:
    pass

try:
    from core.live_recorder import LiveRecorder
except ImportError:
    pass

try:
    from core.main_hunter import MainHunter
except ImportError:
    pass

try:
    from core.map_builder import MapBuilder
except ImportError:
    pass

try:
    from core.obfuscation_engine import ObfuscationEngine
except ImportError:
    pass

try:
    from core.packet_sniffer import PacketSniffer
except ImportError:
    pass

try:
    from core.patch_editor import PatchEditor
except ImportError:
    pass

try:
    from core.pcode_view import PCodeView
except ImportError:
    pass

try:
    from core.pdb_parser import PDBParser
except ImportError:
    pass

try:
    from core.pointer_scanner import PointerScanner
except ImportError:
    pass

try:
    from core.reaper_extensions import *
except ImportError:
    pass

try:
    from core.retdec_bridge import RetDecBridge
except ImportError:
    pass

try:
    from core.rtti_decoder import RTTIDecoder
except ImportError:
    pass

try:
    from core.rtti_namer import RTTINamer
except ImportError:
    pass

try:
    from core.scanner import MemoryScanner
except ImportError:
    pass

try:
    from core.scripting import ScriptEngine
except ImportError:
    pass

try:
    from core.session_recorder import SessionRecorder
except ImportError:
    pass

try:
    from core.sigmatch import SignatureMatcher
except ImportError:
    pass

try:
    from core.source_reconstructor import SourceReconstructor
except ImportError:
    pass

try:
    from core.speed_optimizer import SpeedOptimizer
except ImportError:
    pass

try:
    from core.start_controller import StartController
except ImportError:
    pass

try:
    from core.statistics_engine import StatisticsEngine
except ImportError:
    pass

try:
    from core.suspicious_detector import SuspiciousDetector
except ImportError:
    pass

try:
    from core.symbolic_exec import SymbolicExec
except ImportError:
    pass

try:
    from core.symbolizer import Symbolizer
except ImportError:
    pass

try:
    from core.timeline import Timeline
except ImportError:
    pass

try:
    from core.v0_extensions import *
except ImportError:
    pass

try:
    from core.v11_extensions import *
except ImportError:
    pass

try:
    from core.v15_extensions import *
except ImportError:
    pass

try:
    from core.v16_extensions import *
except ImportError:
    pass

try:
    from core.v19_extensions import *
except ImportError:
    pass

try:
    from core.v20_extensions import *
except ImportError:
    pass

try:
    from core.v4_extensions import *
except ImportError:
    pass

try:
    from core.v5_extensions import *
except ImportError:
    pass

try:
    from core.v6_extensions import *
except ImportError:
    pass

try:
    from core.v7_extensions import *
except ImportError:
    pass

try:
    from core.v8_extensions import *
except ImportError:
    pass

try:
    from core.v9_extensions import *
except ImportError:
    pass

try:
    from core.value_scanner import ValueScanner
except ImportError:
    pass

try:
    from core.vuln_scanner import VulnerabilityScanner
except ImportError:
    pass

try:
    from core.yara_scanner import YaraScanner
except ImportError:
    pass

try:
    from deep_understanding.api_correlator import APICorrelator
except ImportError:
    pass

try:
    from deep_understanding.behavior_tracer import BehaviorTracer
except ImportError:
    pass

try:
    from deep_understanding.live_semantic import LiveSemantic
except ImportError:
    pass

try:
    from deep_understanding.meaning_extractor import MeaningExtractor
except ImportError:
    pass

try:
    from deep_understanding.source_mapper import SourceMapper
except ImportError:
    pass

try:
    from deep_understanding.trace_analyzer import TraceAnalyzer
except ImportError:
    pass

try:
    from export.exporter import Exporter
except ImportError:
    pass

try:
    from export.report_gen import *
except ImportError:
    pass

try:
    from ghidra_methods.bsim_matcher import BSimFeature, BSimMatcher
except ImportError:
    pass

try:
    from ghidra_methods.const_propagation import ConstPropagator
except ImportError:
    pass

try:
    from ghidra_methods.demangler import Demangler
except ImportError:
    pass

try:
    from ghidra_methods.fid_matcher import FunctionID
except ImportError:
    pass

try:
    from ghidra_methods.pcode_engine import PCodeOp, PCodeInstruction, PCodeEngine
except ImportError:
    pass

try:
    from ghidra_methods.signature_db import SignatureDB
except ImportError:
    pass

try:
    from ghidra_methods.slicing_engine import Slicer
except ImportError:
    pass

try:
    from ghidra_methods.type_inference import TypeInference
except ImportError:
    pass

try:
    from gui_pro.auto.auto_controller import AutoController
except ImportError:
    pass

try:
    from gui_pro.auto.auto_recorder import AutoRecorder
except ImportError:
    pass

try:
    from gui_pro.command_bar import DXGCommandBar
except ImportError:
    pass

try:
    from gui_pro.decompilers.native import NativeDecompiler, RetDecBridge, GhidraBridge, DecompilerManager
except ImportError:
    pass

try:
    from gui_pro.error_handler import ErrorHandler
except ImportError:
    pass

try:
    from gui_pro.extension_loader import ExtensionLoader
except ImportError:
    pass

try:
    from gui_pro.icons_helper import *
except ImportError:
    pass

try:
    from gui_pro.ida_api.ida_bytes import *
except ImportError:
    pass

try:
    from gui_pro.ida_api.ida_funcs import func_t
except ImportError:
    pass

try:
    from gui_pro.ida_api.ida_ida import *
except ImportError:
    pass

try:
    from gui_pro.ida_api.ida_idaapi import plugin_t, plugmod_t
except ImportError:
    pass

try:
    from gui_pro.ida_api.ida_kernwin import PluginForm
except ImportError:
    pass

try:
    from gui_pro.ida_api.ida_lines import *
except ImportError:
    pass

try:
    from gui_pro.ida_api.ida_name import *
except ImportError:
    pass

try:
    from gui_pro.ida_api.ida_segment import segment_t
except ImportError:
    pass

try:
    from gui_pro.ida_api.idaapi import plugin_t, plugmod_t, action_desc_t, action_handler_t, PluginForm
except ImportError:
    pass

try:
    from gui_pro.ida_api.idautils import Strings
except ImportError:
    pass

try:
    from gui_pro.ida_api.idc import *
except ImportError:
    pass

try:
    from gui_pro.import_dialog import ImportDialog
except ImportError:
    pass

try:
    from gui_pro.license.activation_dialog import LicenseActivation
except ImportError:
    pass

try:
    from gui_pro.license.manager import LicenseManager
except ImportError:
    pass

try:
    from gui_pro.live_analysis.desktop_export import DesktopExporter
except ImportError:
    pass

try:
    from gui_pro.menu_bar import DXGMenuBar
except ImportError:
    pass

try:
    from gui_pro.panels.decompiled_panel import CHighlighter, DecompiledPanel
except ImportError:
    pass

try:
    from gui_pro.panels.disasm_panel import AsmHighlighter, DisasmPanel
except ImportError:
    pass

try:
    from gui_pro.panels.functions_panel import FunctionsPanel
except ImportError:
    pass

try:
    from gui_pro.panels.hex_panel import HexPanel
except ImportError:
    pass

try:
    from gui_pro.panels.navigation_bar import NavigationBar
except ImportError:
    pass

try:
    from gui_pro.panels.output_panel import OutputPanel
except ImportError:
    pass

try:
    from gui_pro.panels.script_panel import PythonHighlighter, ScriptPanel
except ImportError:
    pass

try:
    from gui_pro.panels.strings_panel import StringsPanel
except ImportError:
    pass

try:
    from gui_pro.plugins_dialog import PluginsDialog
except ImportError:
    pass

try:
    from gui_pro.script_understanding.auto_executor import AutoExecutor
except ImportError:
    pass

try:
    from gui_pro.script_understanding.parser import ScriptIntent, ScriptParser
except ImportError:
    pass

try:
    from gui_pro.scripting.script_engine import ScriptEngine
except ImportError:
    pass

try:
    from gui_pro.scripting.script_library import *
except ImportError:
    pass

try:
    from gui_pro.security.hardware_id import HardwareID
except ImportError:
    pass

try:
    from gui_pro.security.license_core import LicenseCore
except ImportError:
    pass

try:
    from gui_pro.settings_dialog import SettingsDialog
except ImportError:
    pass

try:
    from gui_pro.splash import DXGSplash
except ImportError:
    pass

try:
    from gui_pro.status_bar import DXGStatusBar
except ImportError:
    pass

try:
    from gui_pro.thank_you_screen import ThankYouScreen
except ImportError:
    pass

try:
    from gui_pro.theme import Colors
except ImportError:
    pass

try:
    from gui_pro.toolbar import DXGToolBar
except ImportError:
    pass

try:
    from gui_pro.ultimate.ai_namer import FeatureVector, AINamer
except ImportError:
    pass

try:
    from gui_pro.ultimate.anti_protection import AntiProtection
except ImportError:
    pass

try:
    from gui_pro.ultimate.asset_extractor import AssetExtractor, StringDecryptor
except ImportError:
    pass

try:
    from gui_pro.ultimate.cache_engine import LRUCache, CacheEngine
except ImportError:
    pass

try:
    from gui_pro.ultimate.code_editor import PythonHighlighter, EmbeddedEditor
except ImportError:
    pass

try:
    from gui_pro.ultimate.deep_decompiler import DeepDecompiler, BatchDecompiler
except ImportError:
    pass

try:
    from gui_pro.ultimate.fast_analyzer import FastAnalyzer
except ImportError:
    pass

try:
    from gui_pro.ultimate.ida_names_db import IDANamesDB, AutoNamer
except ImportError:
    pass

try:
    from gui_pro.ultimate.key_extractor import KeyExtractor, SaveGameEditor, MemoryStreamer
except ImportError:
    pass

try:
    from gui_pro.ultimate.live_stats import LiveStats, AntiProtection
except ImportError:
    pass

try:
    from gui_pro.ultimate.session_replay import SessionReplay, PerformanceProfiler
except ImportError:
    pass

try:
    from gui_pro.welcome_wizard import WelcomeWizard
except ImportError:
    pass

try:
    from gui_pro.workflow_engine import WorkflowEngine
except ImportError:
    pass

try:
    from quantum.auto_reasoner import AutoReasoner
except ImportError:
    pass

try:
    from quantum.behavior_model import BehaviorModel
except ImportError:
    pass

try:
    from quantum.event_collector import EventCollector
except ImportError:
    pass

try:
    from quantum.graph_builder import LiveGraphBuilder
except ImportError:
    pass

try:
    from quantum.heatmap import Heatmap
except ImportError:
    pass

try:
    from quantum.ml_predictor import MLPredictor
except ImportError:
    pass

try:
    from quantum.qlg_ui import QLGUI
except ImportError:
    pass

try:
    from quantum.quantum_state import QuantumState
except ImportError:
    pass

try:
    from quantum.relation_engine import RelationEngine
except ImportError:
    pass

try:
    from quantum.semantic_tagger import SemanticTagger
except ImportError:
    pass

try:
    from source_engine.core.ast_builder import ASTNode, Expr, Statement, ASTBuilder
except ImportError:
    pass

try:
    from source_engine.core.cfg_recovery import BasicBlock, CFG, CFGRecovery
except ImportError:
    pass

try:
    from source_engine.core.condition_recovery import Condition, ConditionRecovery
except ImportError:
    pass

try:
    from source_engine.core.dfg_recovery import DataNode, DataFlowGraph
except ImportError:
    pass

try:
    from source_engine.core.loop_recovery import Loop, LoopRecovery
except ImportError:
    pass

try:
    from source_engine.core.session_state import SessionState
except ImportError:
    pass

try:
    from source_engine.core.ssa_transform import SSAValue, SSATransformer
except ImportError:
    pass

try:
    from source_engine.core.struct_recovery import StructField, StructInfo, StructRecovery
except ImportError:
    pass

try:
    from source_engine.core.type_engine import TypeInfo, TypeEngine
except ImportError:
    pass

try:
    from source_engine.core.var_recovery import Variable, VariableRecovery
except ImportError:
    pass

try:
    from source_engine.export.c_generator import CGenerator
except ImportError:
    pass

try:
    from source_engine.pipeline import SourceEngine
except ImportError:
    pass

try:
    from source_engine.refinement.iterative_optimizer import IterativeOptimizer
except ImportError:
    pass

try:
    from source_engine.semantic.magic_strings import MagicStrings
except ImportError:
    pass

try:
    from source_engine.semantic.name_recovery import NameRecovery
except ImportError:
    pass

try:
    from source_engine.semantic.rtti_linker import RTTILinker
except ImportError:
    pass

try:
    from ui.command_bar import CommandBar
except ImportError:
    pass

try:
    from ui.context_menu import ContextMenu
except ImportError:
    pass

try:
    from ui.dashboard import Dashboard
except ImportError:
    pass

try:
    from ui.disasm_view import DisasmView
except ImportError:
    pass

try:
    from ui.ida_ui import IDAUI
except ImportError:
    pass

try:
    from ui.layout_engine import LayoutEngine
except ImportError:
    pass

try:
    from ui.navigator import Navigator
except ImportError:
    pass

try:
    from ui.panels import *
except ImportError:
    pass

try:
    from ui.search import SearchEngine
except ImportError:
    pass

try:
    from ui.status_bar import StatusBar
except ImportError:
    pass

try:
    from ui.theme import *
except ImportError:
    pass

try:
    from ui.themes import *
except ImportError:
    pass

try:
    from ui.tree_view import TreeView
except ImportError:
    pass

try:
    from utils.config import *
except ImportError:
    pass

try:
    from utils.logger import *
except ImportError:
    pass

try:
    from utils.paths import *
except ImportError:
    pass



class DXGMainWindow(QMainWindow):
    """DXG Main Window - IDA Pro Style"""

    def __init__(self, dxg_instance, session=None):
        super().__init__()
        self.dxg = dxg_instance
        self.session = session

        self.setWindowTitle("GameReaper DXG v32 — PRO Edition")
        self.resize(1700, 1000)
        self.setDockNestingEnabled(True)
        self.setStyleSheet(get_stylesheet())

        self.current_addr = 0
        self.history = []
        self.history_pos = -1
        self.hook_events = []

        self.dxg._gui_window = self

        # ============================================
        # ULTIMATE v35 (safe init)
        # ============================================
        self.ai_namer = AINamer() if AINamer else None
        self.session_replay = SessionReplay() if SessionReplay else None
        self.profiler = PerformanceProfiler() if PerformanceProfiler else None
        self.asset_extractor = AssetExtractor() if AssetExtractor else None
        self.string_decryptor = StringDecryptor() if StringDecryptor else None
        self.key_extractor = KeyExtractor() if KeyExtractor else None
        self.save_editor = SaveGameEditor() if SaveGameEditor else None
        self.memory_streamer = MemoryStreamer() if MemoryStreamer else None
        self.anti_protection = AntiProtection() if AntiProtection else None

        # ============================================
        # DECOMPILER
        # ============================================
        self.decompiler_mgr = DecompilerManager() if DecompilerManager else None

        # ============================================
        # AUTO RECORDER (Desktop Export)
        # ============================================
        self.auto_recorder = AutoRecorder(dxg_instance, self) if AutoRecorder else None

        # ============================================
        # BUILD UI
        # ============================================
        self._build_ui()
        self._create_docks()
        self._setup_shortcuts()

        QTimer.singleShot(500, self._initial_load)

    # ============================================
    # BUILD UI
    # ============================================
    def _build_ui(self):
        # Menu
        self.menubar = DXGMenuBar(self)
        self.setMenuBar(self.menubar)

        # Toolbar
        self.toolbar = DXGToolBar(self)
        self.addToolBar(self.toolbar)

        # Nav bar
        nav_container = QWidget()
        nav_container.setStyleSheet(
            "background-color: #252526; border-bottom: 1px solid #3e3e42;"
        )
        nav_layout = QVBoxLayout(nav_container)
        nav_layout.setContentsMargins(0, 0, 0, 0)
        nav_layout.setSpacing(0)

        self.nav_bar = NavigationBar(self)
        self.nav_bar.address_entered.connect(self._on_address_entered)
        self.nav_bar.back_clicked.connect(self.on_nav_back)
        self.nav_bar.forward_clicked.connect(self.on_nav_forward)
        nav_layout.addWidget(self.nav_bar)

        self.addToolBarBreak()
        self._nav_toolbar = self.addToolBar("Navigation")
        self._nav_toolbar.setMovable(False)
        self._nav_toolbar.addWidget(nav_container)
        self._nav_toolbar.setFixedHeight(40)

        # Panels
        self.functions_panel = FunctionsPanel(self)
        self.disasm_panel = DisasmPanel(self)
        self.hex_panel = HexPanel(self)
        self.strings_panel = StringsPanel(self)
        self.decompiled_panel = DecompiledPanel(self)
        self.output_panel = OutputPanel(self)
        self.script_panel = ScriptPanel(self)

        # Connect
        self.functions_panel.function_clicked.connect(self.on_function_click)
        self.functions_panel.function_double_clicked.connect(self.on_function_dclick)
        self.strings_panel.string_clicked.connect(self.on_string_click)

        # Command bar
        self.command_bar = DXGCommandBar(self)
        self.command_bar.setFixedHeight(32)
        self.command_bar.command_entered.connect(self.on_command)

        # Status bar
        self.status_bar = DXGStatusBar(self)
        self.setStatusBar(self.status_bar)

        # Command dock
        cmd_dock = QDockWidget("Command", self)
        cmd_dock.setWidget(self.command_bar)
        cmd_dock.setTitleBarWidget(QWidget())
        cmd_dock.setFeatures(QDockWidget.NoDockWidgetFeatures)
        self.addDockWidget(Qt.BottomDockWidgetArea, cmd_dock)

    def _create_docks(self):
        self.func_dock = QDockWidget("Functions", self)
        self.func_dock.setWidget(self.functions_panel)
        self.addDockWidget(Qt.LeftDockWidgetArea, self.func_dock)

        self.disasm_dock = QDockWidget("Disassembly", self)
        self.disasm_dock.setWidget(self.disasm_panel)
        self.addDockWidget(Qt.TopDockWidgetArea, self.disasm_dock)

        self.hex_dock = QDockWidget("Hex View", self)
        self.hex_dock.setWidget(self.hex_panel)
        self.addDockWidget(Qt.RightDockWidgetArea, self.hex_dock)

        self.decomp_dock = QDockWidget("Decompiled", self)
        self.decomp_dock.setWidget(self.decompiled_panel)
        self.addDockWidget(Qt.RightDockWidgetArea, self.decomp_dock)
        self.tabifyDockWidget(self.hex_dock, self.decomp_dock)
        self.hex_dock.raise_()

        self.strings_dock = QDockWidget("Strings", self)
        self.strings_dock.setWidget(self.strings_panel)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.strings_dock)

        self.output_dock = QDockWidget("Output", self)
        self.output_dock.setWidget(self.output_panel)
        self.addDockWidget(Qt.BottomDockWidgetArea, self.output_dock)
        self.tabifyDockWidget(self.strings_dock, self.output_dock)
        self.strings_dock.raise_()

        self.script_dock = QDockWidget("Scripts", self)
        self.script_dock.setWidget(self.script_panel)
        self.addDockWidget(Qt.RightDockWidgetArea, self.script_dock)
        self.tabifyDockWidget(self.decomp_dock, self.script_dock)

        QTimer.singleShot(100, self._resize_docks)

    def _resize_docks(self):
        try:
            self.resizeDocks(
                [self.func_dock, self.hex_dock, self.decomp_dock],
                [280, 400, 400], Qt.Horizontal
            )
            self.resizeDocks(
                [self.strings_dock, self.output_dock],
                [180, 180], Qt.Vertical
            )
        except Exception:
            pass

    def _setup_shortcuts(self):
        shortcuts = {
            "Ctrl+O": self.on_open,
            "Ctrl+L": self.on_launch_game,
            "Ctrl+P": self.on_pick_process,
            "Ctrl+S": self.on_save,
            "Ctrl+1": lambda: self.show_panel("functions"),
            "Ctrl+2": lambda: self.show_panel("disasm"),
            "Ctrl+3": lambda: self.show_panel("hex"),
            "Ctrl+4": lambda: self.show_panel("strings"),
            "Ctrl+6": lambda: self.show_panel("decompiled"),
            "Ctrl+8": lambda: self.show_panel("output"),
            "Ctrl+9": lambda: self.show_panel("scripts"),
            "F5": self.on_decompile,
            "F1": self.on_help,
            "G": self.on_jump_addr,
            "Ctrl+G": self.on_jump_func,
            "Ctrl+F": self.on_find,
            "Alt+Left": self.on_nav_back,
            "Alt+Right": self.on_nav_forward,
            "Escape": self._focus_command_bar,
        }
        for key, handler in shortcuts.items():
            try:
                sc = QShortcut(QKeySequence(key), self)
                sc.activated.connect(handler)
            except Exception:
                pass

    # ============================================
    # INITIAL LOAD
    # ============================================
    def _initial_load(self):
        self.log("=" * 50)
        self.log("  GameReaper DXG v32 — PRO Edition")
        self.log("  Owner: miui | Discord: miui.1")
        self.log("=" * 50)
        self.log("")
        self.log("Features loaded:")
        self.log(f"  AutoRecorder: {'OK' if self.auto_recorder else 'N/A'}")
        self.log(f"  AI Namer: {'OK' if self.ai_namer else 'N/A'}")
        self.log(f"  Decompiler: {'OK' if self.decompiler_mgr else 'N/A'}")
        self.log(f"  Frida: {'OK' if self.dxg.frida else 'N/A'}")
        self.log("")
        cmds = len([m for m in dir(self.dxg) if m.startswith('cmd_')])
        self.log(f"Commands: {cmds}")
        self.log("")
        self.refresh_all()

    def refresh_all(self):
        try:
            syms = getattr(self.dxg, "symbols", []) or []
            self.functions_panel.load_functions(syms)
            self.nav_bar.load_functions(syms)

            strings = getattr(self.dxg, "_strings", []) or []
            self.strings_panel.load_strings(strings)

            self.log(f"Loaded: {len(syms)} functions, {len(strings)} strings")
        except Exception as e:
            self.log(f"Refresh error: {e}")

    # ============================================
    # FILE ACTIONS
    # ============================================
    def on_open(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open Executable", "",
            "Executables (*.exe *.dll);;All Files (*)"
        )
        if not path:
            return
        self.log(f"Opened: {path}")
        self.dxg.proc_exe = path
        self.dxg.proc_name = Path(path).stem
        self.status_bar.set_status(f"Loaded: {Path(path).name}")

        # Auto analyze
        try:
            if self.auto_recorder:
                self.auto_recorder.analyze_binary(path)
                self.log("Auto-analyze started")
        except Exception as e:
            self.log(f"Analyze error: {e}")

        QMessageBox.information(self, "Loaded",
            f"File: {Path(path).name}\n\n"
            f"Auto-analyze running...\n"
            f"Check Output panel.")

    def on_open_pdb(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Open PDB", "", "PDB Files (*.pdb);;All Files (*)"
        )
        if path:
            self.log(f"PDB: {path}")
            try:
                from core.pdb_parser import PDBParser
                p = PDBParser(path)
                p.load()
                result = p.parse()
                self.log(f"PDB loaded: {result.get('symbols_count', 0)} symbols")
                self.dxg.symbols.extend(p.symbols)
                self.refresh_all()
            except Exception as e:
                self.log(f"PDB error: {e}")

    def on_launch_game(self):
        path, _ = QFileDialog.getOpenFileName(
            self, "Launch Game", "", "Executables (*.exe);;All Files (*)"
        )
        if path:
            self._launch(path)

    def _launch(self, path):
        self.log(f"Launching: {path}")

        def worker():
            try:
                from core.launcher import GameLauncher
                launcher = GameLauncher(
                    callback=lambda m: QTimer.singleShot(0, lambda: self.log(m))
                )
                pid = launcher.launch(path)
                QTimer.singleShot(0, lambda: self._on_launched(pid, path))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"Launch error: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def _on_launched(self, pid, path):
        self.dxg.pid = pid
        self.dxg.proc_exe = path
        self.dxg.proc_name = Path(path).stem
        self.log(f"Launched: PID {pid}")
        self.status_bar.set_status(f"Running: {Path(path).name}")

        # === START AUTO RECORDER ===
        try:
            if self.auto_recorder:
                game_name = Path(path).stem
                self.auto_recorder.start(game_name)
                self.log("Recording started -> Desktop/DXG1/")
        except Exception as e:
            self.log(f"Recorder error: {e}")

        # Attach
        def attach_worker():
            try:
                self.dxg.attach()
                QTimer.singleShot(0, lambda: self.log("Attached"))
                QTimer.singleShot(500, lambda: self.run_cmd("cmd_scan"))
                QTimer.singleShot(1500, lambda: self.run_cmd("cmd_rtti"))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"Attach error: {e}"))

        threading.Thread(target=attach_worker, daemon=True).start()

    def on_pick_process(self):
        try:
            import psutil
            procs = []
            for p in psutil.process_iter(["pid", "name"]):
                procs.append(f"{p.info['pid']} - {p.info['name']}")
            items = procs[:200]
            item, ok = QInputDialog.getItem(
                self, "Pick Process", "Select:", items, 0, False
            )
            if ok and item:
                pid = int(item.split(" - ")[0])
                name = item.split(" - ")[1]
                self._attach_to(pid, name)
        except Exception as e:
            self.log(f"Pick error: {e}")

    def _attach_to(self, pid, name):
        self.log(f"Attaching: {name} (PID {pid})...")

        # Start recording
        try:
            if self.auto_recorder:
                self.auto_recorder.start(name)
                self.log("Recording started -> Desktop/DXG1/")
        except Exception as e:
            self.log(f"Recorder error: {e}")

        def worker():
            try:
                self.dxg.pid = pid
                self.dxg.proc_name = name
                try:
                    import psutil
                    self.dxg.proc_exe = psutil.Process(pid).exe()
                except Exception:
                    pass
                self.dxg.attach()
                QTimer.singleShot(0, lambda: self.log(f"Attached to {name}"))
                QTimer.singleShot(500, lambda: self.run_cmd("cmd_scan"))
                QTimer.singleShot(1500, lambda: self.run_cmd("cmd_rtti"))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"Attach error: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def on_save(self):
        try:
            self.dxg.cmd_export()
            self.log("Saved")
        except Exception as e:
            self.log(f"Save error: {e}")

    def on_export(self):
        self.on_save()

    def on_open_output(self):
        from utils.paths import DXG_ROOT
        try:
            os.startfile(str(DXG_ROOT))
        except Exception:
            self.log(f"Output: {DXG_ROOT}")

    def on_open_desktop(self):
        if self.auto_recorder and self.auto_recorder.session_dir:
            try:
                os.startfile(str(self.auto_recorder.session_dir))
            except Exception:
                self.log(f"Desktop: {self.auto_recorder.session_dir}")
        else:
            self.log("No recording session")

    def on_rename(self):
        self.log("Rename: N")

    def on_comment(self):
        self.log("Comment: ;")

    def on_set_type(self):
        self.log("Type: Y")

    def on_copy(self):
        pass

    def on_copy_addr(self):
        QApplication.clipboard().setText(f"0x{self.current_addr:x}")
        self.log(f"Copied: 0x{self.current_addr:x}")

    def on_prefs(self):
        self.on_settings()

    # ============================================
    # NAVIGATION
    # ============================================
    def _on_address_entered(self, text):
        text = text.strip()
        try:
            addr = int(text, 16)
            self.navigate_to(addr)
            return
        except ValueError:
            pass
        for s in getattr(self.dxg, "symbols", []):
            if text.lower() in str(s.get("name", "")).lower():
                try:
                    a = s.get("addr")
                    addr = int(a, 16) if isinstance(a, str) else a
                    self.navigate_to(addr)
                    return
                except (ValueError, TypeError):
                    pass
        self.log(f"Not found: {text}")

    def on_jump_addr(self):
        addr_str, ok = QInputDialog.getText(self, "Jump", "Address (hex):")
        if ok and addr_str:
            try:
                addr = int(addr_str, 16)
                self.navigate_to(addr)
            except ValueError:
                self.log("Invalid address")

    def on_jump_func(self):
        name, ok = QInputDialog.getText(self, "Jump", "Function:")
        if not ok or not name:
            return
        for s in getattr(self.dxg, "symbols", []):
            if name.lower() in str(s.get("name", "")).lower():
                try:
                    a = s.get("addr")
                    addr = int(a, 16) if isinstance(a, str) else a
                    self.navigate_to(addr)
                    return
                except (ValueError, TypeError):
                    pass
        self.log(f"Not found: {name}")

    def navigate_to(self, addr):
        if not self.dxg.scanner:
            self.log("No process - click Attach first")
            return
        try:
            code = self.dxg.scanner.read(addr, 512)
            if not code:
                self.log(f"Cannot read 0x{addr:x}")
                return
            asm = self.dxg.dis.disasm(code, addr, 40)
            self.disasm_panel.set_disasm(asm, addr)
            self.hex_panel.set_bytes(code[:256], addr)
            self.current_addr = addr
            self.status_bar.set_status(f"0x{addr:x}")
            self.nav_bar.set_address(addr)
            self.history.append(addr)
            self.history_pos = len(self.history) - 1
        except Exception as e:
            self.log(f"Navigate error: {e}")

    def on_nav_back(self):
        if self.history_pos > 0:
            self.history_pos -= 1
            self.navigate_to(self.history[self.history_pos])

    def on_nav_forward(self):
        if self.history_pos < len(self.history) - 1:
            self.history_pos += 1
            self.navigate_to(self.history[self.history_pos])

    def on_find(self):
        text, ok = QInputDialog.getText(self, "Find", "Text:")
        if ok and text:
            self.log(f"Search: {text}")

    def _focus_command_bar(self):
        self.command_bar.focus()

    # ============================================
    # DECOMPILE
    # ============================================
    def on_decompile(self):
        if not self.dxg.scanner:
            self.log("No process")
            return
        addr = self.current_addr
        if addr == 0:
            self.log("No address selected")
            return
        self.log(f"Decompiling 0x{addr:x}...")

        def worker():
            try:
                from source_engine.pipeline import SourceEngine
                engine = SourceEngine()
                if self.dxg.symbols:
                    engine.rtti_linker.add_from_symbols(self.dxg.symbols)
                code = self.dxg.scanner.read(addr, 2048)
                asm = self.dxg.dis.disasm(code, addr, 100)
                result = engine.process_function(asm, addr)

                def update():
                    header = (
                        f"// {result['name']}\n"
                        f"// Source: {result['name_source']} "
                        f"(confidence: {result['name_confidence']:.2f})\n"
                        f"// Address: 0x{addr:x}\n\n"
                    )
                    code_text = header + "\n".join(result["code"])
                    self.decompiled_panel.set_code(
                        code_text,
                        f"{result['name']} · {result['name_source']}"
                    )
                    self.decomp_dock.raise_()

                QTimer.singleShot(0, update)
                QTimer.singleShot(0, lambda: self.log(f"Decompiled: {result['name']}"))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"Decompile error: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def on_full_decompile(self):
        """Full binary decompile"""
        if not self.dxg.proc_exe:
            self.log("No binary loaded - click Open")
            return
        if not self.decompiler_mgr:
            self.log("Decompiler not available")
            return

        self.log(f"Full decompile: {self.dxg.proc_exe}")

        def worker():
            try:
                from utils.paths import DXG_ROOT
                output_dir = DXG_ROOT / "decompiled"
                result = self.decompiler_mgr.decompile_best(
                    self.dxg.proc_exe, output_dir
                )

                def update():
                    if "error" in result:
                        self.log(f"Error: {result['error']}")
                    else:
                        self.log(f"SUCCESS!")
                        self.log(f"  Output: {result.get('output')}")
                        self.log(f"  Functions: {result.get('functions', 0)}")

                QTimer.singleShot(0, update)
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"Error: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def on_hook_all(self):
        """Hook all Frida scripts"""
        if not self.dxg.frida or not self.dxg.frida.session:
            self.log("Frida not attached")
            return

        self.log("=" * 40)
        self.log("HOOKING ALL FRIDA")
        self.log("=" * 40)

        hooks = [
            ("anti_debug_bypass.js", {}),
            ("api_tracer.js", {}),
            ("click_logger.js", {}),
            ("crypto_hook.js", {}),
            ("network_hook.js", {}),
            ("source_extractor.js", {"MODULE": self.dxg.proc_name or "", "ADDRESS": ""}),
        ]

        for name, vars_ in hooks:
            try:
                self.dxg.frida.load_hook(name, vars_)
                self.log(f"  Hook: {name}")
            except Exception as e:
                self.log(f"  Hook {name}: {e}")

    def on_source_extract(self):
        """Extract source from memory"""
        if not self.dxg.frida or not self.dxg.frida.session:
            self.log("Frida not attached")
            return
        self.log("Extracting source...")
        try:
            self.dxg.frida.load_hook(
                "source_extractor.js",
                {"MODULE": self.dxg.proc_name or "", "ADDRESS": ""}
            )
            self.log("Source extractor active")
        except Exception as e:
            self.log(f"Error: {e}")

    def on_start_recording(self):
        """Start recording manually"""
        if not self.auto_recorder:
            self.log("Auto Recorder not available")
            return
        game_name = self.dxg.proc_name or "game"
        self.auto_recorder.start(game_name)
        self.log("Recording started")

    def on_stop_recording(self):
        """Stop recording manually"""
        if self.auto_recorder:
            self.auto_recorder.stop()
            self.log("Recording stopped + saved")

    # ============================================
    # PANELS
    # ============================================
    def show_panel(self, name):
        mapping = {
            "functions": self.func_dock,
            "disasm": self.disasm_dock,
            "hex": self.hex_dock,
            "strings": self.strings_dock,
            "decompiled": self.decomp_dock,
            "output": self.output_dock,
            "scripts": self.script_dock,
        }
        dock = mapping.get(name)
        if dock:
            dock.show()
            dock.raise_()

    def reset_layout(self):
        for dock in [self.func_dock, self.disasm_dock, self.hex_dock,
                     self.strings_dock, self.decomp_dock, self.output_dock,
                     self.script_dock]:
            dock.show()
        self._resize_docks()

    def toggle_fullscreen(self):
        if self.isFullScreen():
            self.showNormal()
        else:
            self.showFullScreen()

    # ============================================
    # EVENTS
    # ============================================
    def on_function_click(self, info):
        try:
            addr = info.get("addr")
            addr = int(addr, 16) if isinstance(addr, str) else addr
            self.navigate_to(addr)
        except (ValueError, TypeError):
            pass

    def on_function_dclick(self, info):
        self.on_function_click(info)

    def on_string_click(self, info):
        try:
            addr = info.get("addr")
            addr = int(addr, 16) if isinstance(addr, str) else addr
            self.navigate_to(addr)
        except (ValueError, TypeError):
            pass

    # ============================================
    # COMMANDS
    # ============================================
    def on_command(self, cmd):
        cmd = cmd.strip()
        if not cmd:
            return
        self.log(f": {cmd}")
        parts = cmd.split()
        c = parts[0].lower()
        args = parts[1:]

        if c in ("help", "?"):
            self.on_help()
        elif c in ("q", "quit", "exit"):
            self.close()
        elif c == "goto" and args:
            try:
                self.navigate_to(int(args[0], 16))
            except ValueError:
                self.log("Invalid address")
        elif c in ("cls", "clear"):
            self.output_panel.clear()
        else:
            self.run_cmd(f"cmd_{c}")

    def run_cmd(self, cmd_name):
        method = getattr(self.dxg, cmd_name, None)
        if not method:
            self.log(f"Unknown: {cmd_name}")
            return
        self.log(f"> {cmd_name}")

        def worker():
            try:
                method()
                QTimer.singleShot(0, self.refresh_all)
                QTimer.singleShot(0, lambda: self.log(f"Done: {cmd_name}"))
            except Exception as e:
                QTimer.singleShot(0, lambda: self.log(f"Error {cmd_name}: {e}"))

        threading.Thread(target=worker, daemon=True).start()

    def log(self, msg):
        try:
            self.output_panel.log(str(msg))
        except Exception:
            print(msg)

    # ============================================
    # DIALOGS
    # ============================================
    def on_import_extensions(self):
        if ImportDialog:
            ImportDialog(self).exec()

    def on_settings(self):
        if SettingsDialog:
            SettingsDialog(self).exec()

    def on_plugins(self):
        if PluginsDialog:
            PluginsDialog(self).exec()

    def on_reset_layout(self):
        self.reset_layout()

    def on_theme_changed(self, name):
        try:
            from .theme import get_stylesheet
            self.setStyleSheet(get_stylesheet())
            self.log(f"Theme: {name}")
        except Exception:
            pass

    # ============================================
    # ULTIMATE v35
    # ============================================
    def on_ai_train(self):
        if not self.ai_namer:
            self.log("AI Namer not available")
            return
        if not self.dxg.symbols or not self.dxg.scanner:
            self.log("Need process + symbols")
            return
        funcs = []
        for s in self.dxg.symbols[:100]:
            try:
                addr = int(s.get("addr", "0x0"), 16) if isinstance(s.get("addr"), str) else s.get("addr")
                code = self.dxg.scanner.read(addr, 256)
                funcs.append({"name": s.get("name", "?"), "code": code, "addr": addr})
            except Exception:
                pass
        count = self.ai_namer.train_batch(funcs)
        self.log(f"AI trained on {count} functions")

    def on_key_extract(self):
        if not self.key_extractor or not self.dxg.scanner:
            self.log("Key Extractor not available")
            return
        self.key_extractor.scanner = self.dxg.scanner
        report = self.key_extractor.report()
        self.log(f"AES: {len(report['aes_keys'])}, Base64: {len(report['base64'])}")

    def on_string_decrypt(self):
        if not self.string_decryptor or not self.dxg.scanner:
            self.log("String Decryptor not available")
            return
        self.log("Scanning...")
        found = 0
        for r in self.dxg.scanner.list_regions(max_size=4*1024*1024)[:10]:
            data = self.dxg.scanner.read(r["start"], min(r["size"], 256*1024))
            if not data:
                continue
            for i in range(0, len(data) - 32, 64):
                chunk = data[i:i+32]
                ratio = sum(1 for b in chunk if 0x20 <= b < 0x7F) / len(chunk)
                if ratio < 0.3:
                    results = self.string_decryptor.try_xor_single(chunk)
                    if results and results[0]["confidence"] > 0.85:
                        found += 1
        self.log(f"{found} encrypted strings")

    def on_memory_stream(self):
        if not self.memory_streamer:
            self.log("Memory Streamer not available")
            return
        if getattr(self.memory_streamer, "running", False):
            self.memory_streamer.stop()
            self.log("Stopped")
        else:
            self.memory_streamer.scanner = self.dxg.scanner
            self.memory_streamer.start()
            self.log("Started")

    def on_asset_extract(self):
        if not self.asset_extractor or not self.dxg.scanner:
            self.log("Asset Extractor not available")
            return
        self.asset_extractor.scanner = self.dxg.scanner
        from utils.paths import DXG_ROOT
        out = DXG_ROOT / "assets"
        result = self.asset_extractor.extract_all_to(out, max_assets=50)
        self.log(f"Found {result['total_found']}, saved {result['saved']}")

    # ============================================
    # CLOSE EVENT
    # ============================================

    def on_detach_frida(self):
        """Detach Frida"""
        try:
            if self.dxg.frida:
                self.dxg.frida.detach()
                self.log("Frida detached")
        except Exception as e:
            self.log(f"Detach error: {e}")

    def on_attach_frida(self):
        """Attach Frida"""
        if not self.dxg.pid:
            self.log("No process - attach first")
            return
        try:
            if self.dxg.frida:
                self.dxg.frida.attach(self.dxg.pid)
                self.log("Frida attached")
        except Exception as e:
            self.log(f"Attach error: {e}")

    def on_frida_api_trace(self):
        """Frida API tracer"""
        self.run_cmd("cmd_api_trace")

    def on_frida_click_log(self):
        """Frida click logger"""
        self.run_cmd("cmd_click_log")

    def on_frida_crypto(self):
        """Frida crypto hook"""
        self.run_cmd("cmd_crypto_hook")

    def on_frida_network(self):
        """Frida network hook"""
        self.run_cmd("cmd_network_hook")

    def on_frida_anti_debug(self):
        """Frida anti-debug bypass"""
        self.run_cmd("cmd_anti_debug_bypass")

    def on_frida_hook_all(self):
        """Hook everything"""
        if not self.dxg.frida or not self.dxg.frida.session:
            self.log("Frida not attached")
            return

        self.log("=" * 40)
        self.log("HOOKING ALL FRIDA")
        self.log("=" * 40)

        hooks = [
            ("anti_debug_bypass.js", {}),
            ("api_tracer.js", {}),
            ("click_logger.js", {}),
            ("crypto_hook.js", {}),
            ("network_hook.js", {}),
            ("source_extractor.js", {"MODULE": self.dxg.proc_name or "", "ADDRESS": ""}),
        ]

        for name, vars_ in hooks:
            try:
                self.dxg.frida.load_hook(name, vars_)
                self.log(f"  Hook: {name}")
            except Exception as e:
                self.log(f"  Hook {name}: {e}")

    def on_analyze_scan(self):
        """AI Memory Scan"""
        self.run_cmd("cmd_scan")

    def on_analyze_sig(self):
        """Signature Scan"""
        self.run_cmd("cmd_sig")

    def on_analyze_main(self):
        """Hunt Main"""
        self.run_cmd("cmd_hunt_main")

    def on_analyze_rtti(self):
        """RTTI / Vtables"""
        self.run_cmd("cmd_rtti")

    def on_analyze_flirt(self):
        """FLIRT Signatures"""
        self.run_cmd("cmd_flirt")

    def on_analyze_obfuscation(self):
        """Obfuscation Detect"""
        self.run_cmd("cmd_obfuscation")

    def on_analyze_deep(self):
        """Deep Search"""
        self.run_cmd("cmd_deep_search")

    def on_analyze_vuln(self):
        """Vulnerability Scan"""
        self.run_cmd("cmd_vuln_scan")

    def on_analyze_suspicious(self):
        """Suspicious Code"""
        self.run_cmd("cmd_suspicious_scan")

    def on_decompiler_ghidra(self):
        """Ghidra Decompile"""
        self.run_cmd("cmd_decompile_with_ghidra")

    def on_decompiler_retdec(self):
        """RetDec Decompile"""
        self.run_cmd("cmd_decompile_retdec")

    def on_decompiler_fusion(self):
        """Fusion Decompile"""
        self.run_cmd("cmd_decompile_fusion")

    def on_decompiler_clean(self):
        """Clean Source"""
        self.run_cmd("cmd_clean_code")

    def on_decompiler_call_tree(self):
        """Call Tree"""
        self.run_cmd("cmd_show_call_tree")

    def on_tools_hex(self):
        """Hex Viewer"""
        self.run_cmd("cmd_hex_view")

    def on_tools_graph(self):
        """Graph View"""
        self.run_cmd("cmd_graph_view")

    def on_tools_pointer(self):
        """Pointer Scanner"""
        self.run_cmd("cmd_pointer_scan")

    def on_tools_value(self):
        """Value Scanner"""
        self.run_cmd("cmd_value_scan")

    def on_tools_breakpoints(self):
        """Breakpoints"""
        self.run_cmd("cmd_breakpoints")

    def on_tools_pcode(self):
        """P-Code View"""
        self.run_cmd("cmd_pcode_view")

    def on_tools_emulator(self):
        """Emulator"""
        self.run_cmd("cmd_emulator")

    def on_tools_yara(self):
        """YARA Scanner"""
        self.run_cmd("cmd_yara")

    def on_tools_api_monitor(self):
        """API Monitor"""
        self.run_cmd("cmd_api_monitor")

    def on_tools_scripting(self):
        """Script Engine"""
        self.run_cmd("cmd_scripting")

    def on_tools_injection(self):
        """Code Injection"""
        self.run_cmd("cmd_injection")

    def on_tools_patch(self):
        """Patch Editor"""
        self.run_cmd("cmd_patch_editor")

    def on_quantum_dashboard(self):
        """Quantum Dashboard"""
        self.run_cmd("cmd_quantum")

    def on_quantum_live(self):
        """Quantum Live Mode"""
        self.run_cmd("cmd_quantum_live")

    def on_quantum_heatmap(self):
        """Quantum Heatmap"""
        self.run_cmd("cmd_heatmap")

    def on_quantum_suggestions(self):
        """AI Suggestions"""
        self.run_cmd("cmd_ai_suggestions")

    def on_quantum_save(self):
        """Save Quantum State"""
        self.run_cmd("cmd_quantum_save")

    def on_advanced_debugger(self):
        """Built-in Debugger"""
        self.run_cmd("cmd_debugger")

    def on_advanced_type_recovery(self):
        """Type Recovery"""
        self.run_cmd("cmd_type_recovery")

    def on_advanced_stealth(self):
        """Stealth Mode"""
        self.run_cmd("cmd_stealth")

    def on_advanced_kernel(self):
        """Kernel Reader"""
        self.run_cmd("cmd_kernel_read")

    def on_advanced_diff(self):
        """Binary Diff"""
        self.run_cmd("cmd_binary_diff")

    def on_advanced_remote(self):
        """Remote Debug"""
        self.run_cmd("cmd_remote_server")

    def on_advanced_script_ide(self):
        """Script IDE"""
        self.run_cmd("cmd_script_ide")

    def on_advanced_auto_docs(self):
        """Auto Docs"""
        self.run_cmd("cmd_auto_docs")

    def on_advanced_shellcode(self):
        """Shellcode Gen"""
        self.run_cmd("cmd_shellcode")

    def on_advanced_exploit(self):
        """Exploit Builder"""
        self.run_cmd("cmd_exploit_builder")

    def on_advanced_ext_store(self):
        """Extension Store"""
        self.run_cmd("cmd_ext_store")

    def on_view_functions(self):
        """Show functions panel"""
        self.show_panel("functions")

    def on_view_disasm(self):
        """Show disasm panel"""
        self.show_panel("disasm")

    def on_view_hex(self):
        """Show hex panel"""
        self.show_panel("hex")

    def on_view_strings(self):
        """Show strings panel"""
        self.show_panel("strings")

    def on_view_decompiled(self):
        """Show decompiled panel"""
        self.show_panel("decompiled")

    def on_view_output(self):
        """Show output panel"""
        self.show_panel("output")

    def on_view_scripts(self):
        """Show scripts panel"""
        self.show_panel("scripts")

    def on_navigate_back(self):
        """Navigate back"""
        self.on_nav_back()

    def on_navigate_forward(self):
        """Navigate forward"""
        self.on_nav_forward()

    def on_navigate_jump(self):
        """Jump to address"""
        self.on_jump_addr()

    def on_navigate_find(self):
        """Find"""
        self.on_find()



    def on_ai_predict(self):
        """AI Predict Names"""
        self.on_ai_train()

    def on_detach_frida(self):
        """Detach Frida"""
        try:
            if self.dxg.frida:
                self.dxg.frida.detach()
                self.log("Frida detached")
        except Exception as e:
            self.log(f"Detach error: {e}")

    def on_frida_hook_all(self):
        """Hook Everything"""
        self.on_hook_all()

    def on_analyze_scan(self): self.run_cmd("cmd_scan")
    def on_analyze_sig(self): self.run_cmd("cmd_sig")
    def on_analyze_main(self): self.run_cmd("cmd_hunt_main")
    def on_analyze_rtti(self): self.run_cmd("cmd_rtti")
    def on_analyze_flirt(self): self.run_cmd("cmd_flirt")
    def on_analyze_obfuscation(self): self.run_cmd("cmd_obfuscation")
    def on_analyze_deep(self): self.run_cmd("cmd_deep_search")
    def on_analyze_vuln(self): self.run_cmd("cmd_vuln_scan")
    def on_analyze_suspicious(self): self.run_cmd("cmd_suspicious_scan")
    def on_decompiler_ghidra(self): self.run_cmd("cmd_decompile_with_ghidra")
    def on_decompiler_retdec(self): self.run_cmd("cmd_decompile_retdec")
    def on_decompiler_fusion(self): self.run_cmd("cmd_decompile_fusion")
    def on_decompiler_clean(self): self.run_cmd("cmd_clean_code")
    def on_decompiler_call_tree(self): self.run_cmd("cmd_show_call_tree")
    def on_tools_hex(self): self.run_cmd("cmd_hex_view")
    def on_tools_graph(self): self.run_cmd("cmd_graph_view")
    def on_tools_pointer(self): self.run_cmd("cmd_pointer_scan")
    def on_tools_value(self): self.run_cmd("cmd_value_scan")
    def on_tools_breakpoints(self): self.run_cmd("cmd_breakpoints")
    def on_tools_pcode(self): self.run_cmd("cmd_pcode_view")
    def on_tools_emulator(self): self.run_cmd("cmd_emulator")
    def on_tools_yara(self): self.run_cmd("cmd_yara")
    def on_tools_api_monitor(self): self.run_cmd("cmd_api_monitor")
    def on_tools_scripting(self): self.run_cmd("cmd_scripting")
    def on_tools_injection(self): self.run_cmd("cmd_injection")
    def on_tools_patch(self): self.run_cmd("cmd_patch_editor")
    def on_quantum_dashboard(self): self.run_cmd("cmd_quantum")
    def on_quantum_live(self): self.run_cmd("cmd_quantum_live")
    def on_quantum_heatmap(self): self.run_cmd("cmd_heatmap")
    def on_quantum_suggestions(self): self.run_cmd("cmd_ai_suggestions")
    def on_quantum_save(self): self.run_cmd("cmd_quantum_save")
    def on_advanced_debugger(self): self.run_cmd("cmd_debugger")
    def on_advanced_type_recovery(self): self.run_cmd("cmd_type_recovery")
    def on_advanced_stealth(self): self.run_cmd("cmd_stealth")
    def on_advanced_kernel(self): self.run_cmd("cmd_kernel_read")
    def on_advanced_diff(self): self.run_cmd("cmd_binary_diff")
    def on_advanced_remote(self): self.run_cmd("cmd_remote_server")
    def on_advanced_script_ide(self): self.run_cmd("cmd_script_ide")
    def on_advanced_auto_docs(self): self.run_cmd("cmd_auto_docs")
    def on_advanced_shellcode(self): self.run_cmd("cmd_shellcode")
    def on_advanced_exploit(self): self.run_cmd("cmd_exploit_builder")
    def on_advanced_ext_store(self): self.run_cmd("cmd_ext_store")


    def on_session_toggle(self):
        """Session Record Toggle"""
        try:
            if self.session_replay:
                if getattr(self.session_replay, "recording", False):
                    self.session_replay.stop()
                    self.log("Session stopped")
                else:
                    self.session_replay.start()
                    self.log("Session started")
            else:
                self.log("Session Replay not available")
        except Exception as e:
            self.log(f"Error: {e}")

    def on_ai_predict(self):
        """AI Predict Names"""
        self.on_ai_train()

    def on_detach_frida(self):
        """Detach Frida"""
        try:
            if self.dxg.frida:
                self.dxg.frida.detach()
                self.log("Frida detached")
        except Exception as e:
            self.log(f"Error: {e}")

    def on_hook_all(self):
        """Hook Everything"""
        if not self.dxg.frida or not self.dxg.frida.session:
            self.log("Frida not attached")
            return
        self.log("Hooking all...")
        hooks = [
            ("anti_debug_bypass.js", {}),
            ("api_tracer.js", {}),
            ("click_logger.js", {}),
            ("crypto_hook.js", {}),
            ("network_hook.js", {}),
            ("source_extractor.js", {"MODULE": self.dxg.proc_name or "", "ADDRESS": ""}),
        ]
        for name, vars_ in hooks:
            try:
                self.dxg.frida.load_hook(name, vars_)
                self.log(f"  {name}")
            except Exception as e:
                self.log(f"  {name}: {e}")

    def on_source_extract(self): self.run_cmd("cmd_frida_hook")
    def on_api_trace(self): self.run_cmd("cmd_api_trace")
    def on_click_log(self): self.run_cmd("cmd_click_log")
    def on_crypto_hook(self): self.run_cmd("cmd_crypto_hook")
    def on_network_hook(self): self.run_cmd("cmd_network_hook")
    def on_anti_debug_bypass(self): self.run_cmd("cmd_anti_debug_bypass")
    def on_analyze_scan(self): self.run_cmd("cmd_scan")
    def on_analyze_sig(self): self.run_cmd("cmd_sig")
    def on_analyze_main(self): self.run_cmd("cmd_hunt_main")
    def on_analyze_rtti(self): self.run_cmd("cmd_rtti")
    def on_analyze_flirt(self): self.run_cmd("cmd_flirt")
    def on_analyze_obfuscation(self): self.run_cmd("cmd_obfuscation")
    def on_analyze_deep(self): self.run_cmd("cmd_deep_search")
    def on_analyze_vuln(self): self.run_cmd("cmd_vuln_scan")
    def on_analyze_suspicious(self): self.run_cmd("cmd_suspicious_scan")
    def on_analyze_pdb(self): self.run_cmd("cmd_pdb")
    def on_analyze_bind(self): self.run_cmd("cmd_bind_all")
    def on_decompiler_ghidra(self): self.on_full_decompile()
    def on_decompiler_retdec(self): self.on_full_decompile()
    def on_decompiler_fusion(self): self.on_full_decompile()
    def on_decompiler_clean(self): self.run_cmd("cmd_clean_code")
    def on_decompiler_call_tree(self): self.run_cmd("cmd_show_call_tree")
    def on_tools_hex(self): self.run_cmd("cmd_hex_view")
    def on_tools_graph(self): self.run_cmd("cmd_graph_view")
    def on_tools_pointer(self): self.run_cmd("cmd_pointer_scan")
    def on_tools_value(self): self.run_cmd("cmd_value_scan")
    def on_tools_breakpoints(self): self.run_cmd("cmd_breakpoints")
    def on_tools_pcode(self): self.run_cmd("cmd_pcode_view")
    def on_tools_emulator(self): self.run_cmd("cmd_emulator")
    def on_tools_yara(self): self.run_cmd("cmd_yara")
    def on_tools_api_monitor(self): self.run_cmd("cmd_api_monitor")
    def on_tools_scripting(self): self.run_cmd("cmd_scripting")
    def on_tools_injection(self): self.run_cmd("cmd_injection")
    def on_tools_patch(self): self.run_cmd("cmd_patch_editor")
    def on_quantum_dashboard(self): self.run_cmd("cmd_quantum")
    def on_quantum_live(self): self.run_cmd("cmd_quantum_live")
    def on_quantum_heatmap(self): self.run_cmd("cmd_heatmap")
    def on_quantum_suggestions(self): self.run_cmd("cmd_ai_suggestions")
    def on_quantum_save(self): self.run_cmd("cmd_quantum_save")
    def on_advanced_debugger(self): self.run_cmd("cmd_debugger")
    def on_advanced_type_recovery(self): self.run_cmd("cmd_type_recovery")
    def on_advanced_stealth(self): self.run_cmd("cmd_stealth")
    def on_advanced_kernel(self): self.run_cmd("cmd_kernel_read")
    def on_advanced_diff(self): self.run_cmd("cmd_binary_diff")
    def on_advanced_remote(self): self.run_cmd("cmd_remote_server")
    def on_advanced_script_ide(self): self.run_cmd("cmd_script_ide")
    def on_advanced_auto_docs(self): self.run_cmd("cmd_auto_docs")
    def on_advanced_shellcode(self): self.run_cmd("cmd_shellcode")
    def on_advanced_exploit(self): self.run_cmd("cmd_exploit_builder")
    def on_advanced_ext_store(self): self.run_cmd("cmd_ext_store")
    def on_view_functions(self): self.show_panel("functions")
    def on_view_disasm(self): self.show_panel("disasm")
    def on_view_hex(self): self.show_panel("hex")
    def on_view_strings(self): self.show_panel("strings")
    def on_view_decompiled(self): self.show_panel("decompiled")
    def on_view_output(self): self.show_panel("output")
    def on_view_scripts(self): self.show_panel("scripts")
    def on_navigate_back(self): self.on_nav_back()
    def on_navigate_forward(self): self.on_nav_forward()
    def on_navigate_jump(self): self.on_jump_addr()
    def on_navigate_find(self): self.on_find()
    def on_profiler_report(self): self.run_cmd("cmd_profiler_report")
    def on_asset_extract(self): self.run_cmd("cmd_asset_extract")
    def on_string_decrypt(self): self.run_cmd("cmd_string_decrypt")
    def on_key_extract(self): self.run_cmd("cmd_key_extract")
    def on_save_editor_open(self): self.run_cmd("cmd_save_editor_open")
    def on_memory_stream(self): self.run_cmd("cmd_memory_stream")
    def on_anti_protection(self): self.run_cmd("cmd_anti_protection")
    def on_ai_train(self): self.run_cmd("cmd_ai_train")
    def on_full_decompile(self): self.run_cmd("cmd_export")


    def closeEvent(self, event):
        """Stop recording on close"""
        try:
            if self.auto_recorder:
                self.auto_recorder.stop()
                self.log("Recording saved to Desktop")
        except Exception:
            pass
        event.accept()

    # ============================================
    # HELP
    # ============================================
    def on_help(self):
        QMessageBox.information(self, "DXG Help", """
GameReaper DXG - Commands & Shortcuts

WORKFLOW:
  Open    -> Load EXE file
  Launch  -> Start game + auto record
  Attach  -> Pick running process

AUTO RECORDING:
  Launch game -> auto starts
  Play -> every click logged
  Close -> saved to Desktop/DXG1/

NAVIGATION:
  G          Jump to address
  Ctrl+G     Jump to function
  Ctrl+F     Find
  Alt+Left   Back
  Alt+Right  Forward
  Escape     Focus command bar

PANELS:
  Ctrl+1-9   Toggle panels
  F5         Decompile
  F1         Help

DECOMPILER:
  F5             Decompile current
  Menu -> Decompile -> Full binary
""")

    def on_shortcuts(self):
        self.on_help()

    def on_check_frida(self):
        try:
            import frida
            QMessageBox.information(self, "Frida", "Frida OK")
        except ImportError:
            QMessageBox.warning(self, "Frida", "Not installed")

    def on_sysinfo(self):
        import platform
        info = f"OS: {platform.system()}\n"
        info += f"Python: {sys.version.split()[0]}\n"
        cmds = len([m for m in dir(self.dxg) if m.startswith('cmd_')])
        info += f"Commands: {cmds}"
        QMessageBox.information(self, "Info", info)

    def on_about(self):
        QMessageBox.information(self, "About", """
GameReaper DXG v32 — PRO Edition

IDA Pro-Style Reverse Engineering Suite
Owner: miui | Discord: miui.1

AutoRecorder + Desktop Export + RTTI Linking
All rights reserved © 2026
""")


def launch_gui(dxg_instance, session=None):
    app = QApplication.instance() or QApplication(sys.argv)
    app.setApplicationName("GameReaper DXG")
    window = DXGMainWindow(dxg_instance, session)
    window.show()
    return app.exec()
