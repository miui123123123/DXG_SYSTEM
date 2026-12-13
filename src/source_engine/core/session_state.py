"""
Session State - Shared state between all UI components
"""
from dataclasses import dataclass, field
from typing import Optional, List, Dict, Any
from pathlib import Path
import time


@dataclass
class SessionState:
    """Global session state"""
    # Session info
    session_id: str = ""
    started_at: float = 0
    workflow: str = ""  # "static", "dynamic", "full"

    # Target
    target_path: Optional[str] = None
    target_pdb: Optional[str] = None
    target_name: str = ""
    pid: Optional[int] = None

    # Analysis results
    functions: List[Dict] = field(default_factory=list)
    symbols: List[Dict] = field(default_factory=list)
    rtti_classes: List[Dict] = field(default_factory=list)
    strings: List[Dict] = field(default_factory=list)
    hooks: List[Dict] = field(default_factory=list)
    real_names: Dict = field(default_factory=dict)

    # Decompilation
    decompiled: Dict[int, str] = field(default_factory=dict)  # addr → C code

    # UI state
    current_addr: int = 0
    navigation_history: List[int] = field(default_factory=list)
    history_pos: int = -1

    # Status
    status: str = "idle"
    is_analyzing: bool = False
    progress: float = 0.0

    def __post_init__(self):
        if not self.session_id:
            self.session_id = f"session_{int(time.time())}"
        if not self.started_at:
            self.started_at = time.time()

    def set_target(self, path, pdb=None):
        self.target_path = str(path)
        self.target_pdb = str(pdb) if pdb else None
        self.target_name = Path(path).stem

    def add_function(self, func):
        self.functions.append(func)

    def navigate(self, addr):
        if self.navigation_history and self.navigation_history[-1] == addr:
            return
        self.navigation_history = self.navigation_history[:self.history_pos + 1]
        self.navigation_history.append(addr)
        self.history_pos = len(self.navigation_history) - 1
        self.current_addr = addr

    def go_back(self):
        if self.history_pos > 0:
            self.history_pos -= 1
            self.current_addr = self.navigation_history[self.history_pos]
            return self.current_addr
        return None

    def go_forward(self):
        if self.history_pos < len(self.navigation_history) - 1:
            self.history_pos += 1
            self.current_addr = self.navigation_history[self.history_pos]
            return self.current_addr
        return None

    def stats(self):
        return {
            "session_id": self.session_id,
            "workflow": self.workflow,
            "target": self.target_name,
            "functions": len(self.functions),
            "symbols": len(self.symbols),
            "rtti": len(self.rtti_classes),
            "strings": len(self.strings),
            "hooks": len(self.hooks),
            "real_names": len(self.real_names),
            "decompiled": len(self.decompiled),
            "uptime": time.time() - self.started_at,
        }
