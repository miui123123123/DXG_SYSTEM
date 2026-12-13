"""
Menu Bar - IDA Pro style with icons
"""
from PySide6.QtWidgets import QMenuBar, QMenu
from PySide6.QtGui import QAction, QKeySequence, QIcon

try:
    from .icons_helper import load_icon
except ImportError:
    def load_icon(name, size=16):
        return QIcon()


class DXGMenuBar(QMenuBar):
    """IDA Pro-style menu bar with icons"""

    def __init__(self, parent_window):
        super().__init__(parent_window)
        self.window = parent_window
        self._build_menus()

    def _build_menus(self):
        self._build_file()
        self._build_edit()
        self._build_view()
        self._build_navigate()
        self._build_analysis()
        self._build_frida()
        self._build_decompiler()
        self._build_tools()
        self._build_source_engine()
        self._build_quantum()
        self._build_advanced()
        self._build_options()
        self._build_ultimate_v35()
        self._build_help()

    def _add(self, menu, label, shortcut, handler, icon_name=None):
        """Add menu action"""
        if icon_name:
            action = QAction(load_icon(icon_name, 16), label, self.window)
        else:
            action = QAction(label, self.window)
        
        if shortcut:
            action.setShortcut(QKeySequence(shortcut))
        
        action.triggered.connect(handler)
        menu.addAction(action)
        return action

    # ============================================
    def _build_file(self):
        menu = self.addMenu("File")
        self._add(menu, "Open Executable...", "Ctrl+O", self.window.on_open, "folder")
        self._add(menu, "Open PDB...", "", self.window.on_open_pdb, "pdb")
        menu.addSeparator()
        self._add(menu, "Launch Game...", "Ctrl+L", self.window.on_launch_game, "launch")
        self._add(menu, "Attach to Process...", "Ctrl+P", self.window.on_pick_process, "attach")
        menu.addSeparator()
        self._add(menu, "Save Project", "Ctrl+S", self.window.on_save, "save")
        self._add(menu, "Export Report", "Ctrl+E", self.window.on_export, "export")
        self._add(menu, "Open Output Folder", "", self.window.on_open_output, "folder")
        menu.addSeparator()
        self._add(menu, "Exit", "Alt+F4", self.window.close, "exit")

    def _build_edit(self):
        menu = self.addMenu("Edit")
        self._add(menu, "Undo", "Ctrl+Z", lambda: None)
        self._add(menu, "Redo", "Ctrl+Y", lambda: None)
        menu.addSeparator()
        self._add(menu, "Rename Symbol", "N", self.window.on_rename)
        self._add(menu, "Add Comment", ";", self.window.on_comment)
        self._add(menu, "Set Type", "Y", self.window.on_set_type)
        menu.addSeparator()
        self._add(menu, "Copy", "Ctrl+C", self.window.on_copy)
        self._add(menu, "Copy Address", "Ctrl+Shift+C", self.window.on_copy_addr)
        menu.addSeparator()
        self._add(menu, "Preferences...", "", self.window.on_prefs)

    def _build_view(self):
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
        self._add(menu, "Reset Layout", "", self.window.reset_layout)

    def _build_navigate(self):
        menu = self.addMenu("Navigate")
        self._add(menu, "Jump to Address...", "G", self.window.on_jump_addr, "jump")
        self._add(menu, "Jump to Function...", "Ctrl+G", self.window.on_jump_func, "jump")
        menu.addSeparator()
        self._add(menu, "Back", "Alt+Left", self.window.on_nav_back, "back")
        self._add(menu, "Forward", "Alt+Right", self.window.on_nav_forward, "forward")
        menu.addSeparator()
        self._add(menu, "Find Text...", "Ctrl+F", self.window.on_find, "find")

    def _build_analysis(self):
        menu = self.addMenu("Analysis")
        self._add(menu, "AI Memory Scan", "", lambda: self.window.run_cmd("cmd_scan"), "scan")
        self._add(menu, "Signature Scan (AOB)", "", lambda: self.window.run_cmd("cmd_sig"), "signature")
        self._add(menu, "Hunt Main Function", "", lambda: self.window.run_cmd("cmd_hunt_main"), "main")
        menu.addSeparator()
        self._add(menu, "RTTI / Vtables", "", lambda: self.window.run_cmd("cmd_rtti"), "rtti_tree")
        self._add(menu, "RTTI Auto-Namer", "", lambda: self.window.run_cmd("cmd_rtti_namer"), "tag")
        self._add(menu, "FLIRT Signatures", "", lambda: self.window.run_cmd("cmd_flirt"), "flirt")
        self._add(menu, "Obfuscation Detect", "", lambda: self.window.run_cmd("cmd_obfuscation"), "obfuscation")
        menu.addSeparator()
        self._add(menu, "Deep Search", "", lambda: self.window.run_cmd("cmd_deep_search"), "deep_search")
        self._add(menu, "Vulnerability Scan", "", lambda: self.window.run_cmd("cmd_vuln_scan"), "vuln")
        self._add(menu, "Suspicious Code", "", lambda: self.window.run_cmd("cmd_suspicious_scan"), "suspicious")
        menu.addSeparator()
        self._add(menu, "PDB Symbols", "", lambda: self.window.run_cmd("cmd_pdb"), "pdb")
        self._add(menu, "Bind All Functions", "", lambda: self.window.run_cmd("cmd_bind_all"), "bind")

    def _build_frida(self):
        menu = self.addMenu("Frida")
        self._add(menu, "Hook Everything", "", lambda: self.window.run_cmd("cmd_frida_hook"), "hook")
        menu.addSeparator()
        self._add(menu, "API Tracer", "", lambda: self.window.run_cmd("cmd_api_trace"), "api")
        self._add(menu, "Click Logger", "", lambda: self.window.run_cmd("cmd_click_log"), "click")
        self._add(menu, "Crypto Hook", "", lambda: self.window.run_cmd("cmd_crypto_hook"), "crypto")
        self._add(menu, "Network Hook", "", lambda: self.window.run_cmd("cmd_network_hook"), "network")
        self._add(menu, "Anti-Debug Bypass", "", lambda: self.window.run_cmd("cmd_anti_debug_bypass"), "anti_debug")
        menu.addSeparator()
        self._add(menu, "Detach All", "", self.window.on_detach_frida)

    def _build_decompiler(self):
        menu = self.addMenu("Decompiler")
        self._add(menu, "Decompile (Ghidra)", "F5", self.window.on_decompile, "decompile")
        self._add(menu, "Decompile (RetDec)", "", lambda: self.window.run_cmd("cmd_decompile_retdec"), "decompile")
        self._add(menu, "Fusion Decompile", "", lambda: self.window.run_cmd("cmd_decompile_fusion"), "decompile")
        menu.addSeparator()
        self._add(menu, "Clean Source", "", lambda: self.window.run_cmd("cmd_clean_code"), "clean")
        self._add(menu, "Call Tree", "", lambda: self.window.run_cmd("cmd_show_call_tree"), "call_tree")

    def _build_tools(self):
        menu = self.addMenu("Tools")
        self._add(menu, "Hex Viewer", "", lambda: self.window.run_cmd("cmd_hex_view"), "hex")
        self._add(menu, "Graph View", "Space", lambda: self.window.run_cmd("cmd_graph_view"), "activity")
        self._add(menu, "Pointer Scanner", "", lambda: self.window.run_cmd("cmd_pointer_scan"), "pointer")
        self._add(menu, "Value Scanner", "", lambda: self.window.run_cmd("cmd_value_scan"), "value")
        menu.addSeparator()
        self._add(menu, "Breakpoints", "", lambda: self.window.run_cmd("cmd_breakpoints"), "breakpoints")
        self._add(menu, "P-Code View", "", lambda: self.window.run_cmd("cmd_pcode_view"), "pcode")
        menu.addSeparator()
        self._add(menu, "Emulator", "", lambda: self.window.run_cmd("cmd_emulator"), "emulator")
        self._add(menu, "YARA Scanner", "", lambda: self.window.run_cmd("cmd_yara"), "file")
        self._add(menu, "API Monitor", "", lambda: self.window.run_cmd("cmd_api_monitor"), "api")
        self._add(menu, "Script Engine", "F7", lambda: self.window.run_cmd("cmd_scripting"), "script")
        menu.addSeparator()
        self._add(menu, "Code Injection", "", lambda: self.window.run_cmd("cmd_injection"), "shellcode")
        self._add(menu, "Patch Editor", "", lambda: self.window.run_cmd("cmd_patch_editor"), "code")

    def _build_options(self):
        """Options menu (Settings + Plugins + Import)"""
        menu = self.addMenu("Options")
        self._add(menu, "Settings...", "Ctrl+,", self.window.on_settings, "pcode")
        self._add(menu, "Plugins...", "Ctrl+Shift+P", self.window.on_plugins, "extensions")
        menu.addSeparator()
        self._add(menu, "Import Extensions...", "Ctrl+Shift+I", self.window.on_import_extensions, "export")
        menu.addSeparator()
        self._add(menu, "Reset Layout", "", self.window.on_reset_layout)

    def _build_source_engine(self):
        menu = self.addMenu("Source Engine")
        self._add(menu, "Extract Real Names", "", lambda: self.window.run_cmd("cmd_extract_real_names"), "tag")
        self._add(menu, "Recover Function (v20)", "", lambda: self.window.run_cmd("cmd_recover_function"), "decompile")
        self._add(menu, "Batch Recovery", "", lambda: self.window.run_cmd("cmd_batch_recovery"), "decompile")
        self._add(menu, "Export Full Project", "", lambda: self.window.run_cmd("cmd_export_project"), "export")
        menu.addSeparator()
        self._add(menu, "Advanced Analysis", "", lambda: self.window.run_cmd("cmd_advanced_analysis"), "scan")

    def _build_quantum(self):
        menu = self.addMenu("Quantum")
        self._add(menu, "Dashboard", "", lambda: self.window.run_cmd("cmd_quantum"), "quantum")
        self._add(menu, "Live Mode", "", lambda: self.window.run_cmd("cmd_quantum_live"), "live")
        self._add(menu, "Heatmap", "", lambda: self.window.run_cmd("cmd_heatmap"), "heatmap")
        self._add(menu, "AI Suggestions", "", lambda: self.window.run_cmd("cmd_ai_suggestions"), "ai")
        menu.addSeparator()
        self._add(menu, "Save Quantum State", "", lambda: self.window.run_cmd("cmd_quantum_save"), "save_quantum")

    def _build_advanced(self):
        menu = self.addMenu("Advanced")
        self._add(menu, "Debugger", "", lambda: self.window.run_cmd("cmd_debugger"), "debugger")
        self._add(menu, "Type Recovery", "", lambda: self.window.run_cmd("cmd_type_recovery"), "type_recovery")
        self._add(menu, "Stealth Mode", "", lambda: self.window.run_cmd("cmd_stealth"), "stealth")
        self._add(menu, "Kernel Reader", "", lambda: self.window.run_cmd("cmd_kernel_read"), "kernel")
        menu.addSeparator()
        self._add(menu, "Binary Diff", "", lambda: self.window.run_cmd("cmd_binary_diff"), "binary_diff")
        self._add(menu, "Remote Debug", "", lambda: self.window.run_cmd("cmd_remote_server"), "remote")
        self._add(menu, "Script IDE", "", lambda: self.window.run_cmd("cmd_script_ide"), "script_ide")
        self._add(menu, "Auto Docs", "", lambda: self.window.run_cmd("cmd_auto_docs"), "auto_docs")
        menu.addSeparator()
        self._add(menu, "Shellcode Gen", "", lambda: self.window.run_cmd("cmd_shellcode"), "shellcode")
        self._add(menu, "Exploit Builder", "", lambda: self.window.run_cmd("cmd_exploit_builder"), "exploit")
        self._add(menu, "Extension Store", "", lambda: self.window.run_cmd("cmd_ext_store"), "extensions")

    def _build_ultimate_v35(self):
        """Ultimate v35 features menu"""
        menu = self.addMenu("Ultimate v35")
        self._add(menu, "AI Function Namer", "", self.window.on_ai_train, "ai")
        self._add(menu, "AI Predict Names", "", self.window.on_ai_predict, "ai")
        menu.addSeparator()
        self._add(menu, "Session Record Toggle", "", self.window.on_session_toggle, "save")
        self._add(menu, "Performance Profiler", "", self.window.on_profiler_report, "activity")
        menu.addSeparator()
        self._add(menu, "Extract Assets", "", self.window.on_asset_extract, "export")
        self._add(menu, "Decrypt Strings", "", self.window.on_string_decrypt, "crypto")
        self._add(menu, "Extract Keys", "", self.window.on_key_extract, "key")
        menu.addSeparator()
        self._add(menu, "Save Game Editor", "", self.window.on_save_editor_open, "save")
        self._add(menu, "Memory Streamer", "", self.window.on_memory_stream, "live")

    def _build_help(self):
        menu = self.addMenu("Help")
        self._add(menu, "Documentation", "F1", self.window.on_help, "help")
        self._add(menu, "Keyboard Shortcuts", "", self.window.on_shortcuts, "help")
        menu.addSeparator()
        self._add(menu, "Check Frida", "", self.window.on_check_frida)
        self._add(menu, "System Info", "", self.window.on_sysinfo, "sysinfo")
        menu.addSeparator()
        self._add(menu, "About DXG", "", self.window.on_about, "about")


# Patch existing class with new methods
def _patch_menu():
    """Add settings + plugins handlers"""
    pass
