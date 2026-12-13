"""
Built-in Debugger - x64dbg/WinDbg style
Supports: breakpoints, stepping, register inspection, memory editing
"""
import sys
import time
import threading
from enum import Enum

IS_WIN = sys.platform == "win32"

if IS_WIN:
    import ctypes
    from ctypes import wintypes
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)


class DebugState(Enum):
    STOPPED = "stopped"
    RUNNING = "running"
    PAUSED = "paused"
    STEPPING = "stepping"
    EXITED = "exited"


class BreakpointType(Enum):
    SOFTWARE = "software"   # 0xCC
    HARDWARE = "hardware"   # DR0-DR3
    MEMORY = "memory"       # Guard pages
    CONDITIONAL = "cond"    # با شرط


class Debugger:
    """Software/Hardware debugging engine"""

    def __init__(self, pid=None):
        self.pid = pid
        self.state = DebugState.STOPPED
        self.breakpoints = {}       # addr -> {type, condition, hits, enabled}
        self.hardware_bps = []      # up to 4
        self.watchpoints = []       # memory watch
        self.registers = {}
        self.threads = {}
        self.call_stack = []
        self.log = []
        self.callbacks = {
            "on_break": [],
            "on_step": [],
            "on_exception": [],
            "on_exit": [],
        }
        self._lock = threading.Lock()

    # ============================================
    # ATTACH / DETACH
    # ============================================
    def attach(self, pid):
        """Attach to process as debugger"""
        if not IS_WIN:
            return {"error": "Debugger requires Windows"}

        DEBUG_ALL = 0x00000001
        self.pid = pid
        self.handle = kernel32.OpenProcess(
            0x1F0FFF, False, pid
        )
        if not self.handle:
            return {"error": f"OpenProcess failed: {ctypes.get_last_error()}"}

        # DebugActiveProcess
        if not kernel32.DebugActiveProcess(pid):
            return {"error": f"DebugActiveProcess failed: {ctypes.get_last_error()}"}

        self.state = DebugState.PAUSED
        self.log.append({"ts": time.time(), "event": "attached", "pid": pid})
        return {"status": "attached", "pid": pid}

    def detach(self):
        """Detach from process"""
        if IS_WIN and hasattr(self, "handle"):
            kernel32.DebugActiveProcessStop(self.pid)
            kernel32.CloseHandle(self.handle)
        self.state = DebugState.STOPPED
        return {"status": "detached"}

    # ============================================
    # BREAKPOINTS
    # ============================================
    def set_breakpoint(self, addr, bp_type=BreakpointType.SOFTWARE, condition=None):
        """Set a breakpoint"""
        bp = {
            "addr": addr,
            "type": bp_type.value,
            "condition": condition,
            "hits": 0,
            "enabled": True,
            "original_byte": None,
        }

        if bp_type == BreakpointType.SOFTWARE:
            # Save original byte, write 0xCC
            if IS_WIN and hasattr(self, "handle"):
                original = self._read_memory(addr, 1)
                bp["original_byte"] = original
                self._write_memory(addr, b"\xcc")

        self.breakpoints[addr] = bp
        self.log.append({"ts": time.time(), "event": "bp_set", "addr": hex(addr), "type": bp_type.value})
        return bp

    def set_hardware_bp(self, addr, length=1, condition=None):
        """Set hardware breakpoint (max 4)"""
        if len(self.hardware_bps) >= 4:
            return {"error": "Max 4 hardware breakpoints"}
        hw = {
            "addr": addr,
            "length": length,
            "condition": condition,
            "index": len(self.hardware_bps),
        }
        self.hardware_bps.append(hw)
        return hw

    def set_watchpoint(self, addr, length=4, watch_type="write"):
        """Set memory watchpoint"""
        wp = {"addr": addr, "length": length, "type": watch_type}
        self.watchpoints.append(wp)
        return wp

    def remove_breakpoint(self, addr):
        """Remove a breakpoint"""
        if addr in self.breakpoints:
            bp = self.breakpoints[addr]
            if bp["type"] == "software" and bp.get("original_byte"):
                self._write_memory(addr, bp["original_byte"])
            del self.breakpoints[addr]
            return True
        return False

    def list_breakpoints(self):
        return list(self.breakpoints.values())

    # ============================================
    # EXECUTION CONTROL
    # ============================================
    def run(self):
        self.state = DebugState.RUNNING
        return {"status": "running"}

    def pause(self):
        if IS_WIN and hasattr(self, "handle"):
            kernel32.DebugBreakProcess(self.handle)
        self.state = DebugState.PAUSED
        return {"status": "paused"}

    def step_into(self):
        """Step one instruction"""
        if IS_WIN and hasattr(self, "handle"):
            # Set trap flag
            context = self._get_thread_context()
            if context:
                context.EFlags |= 0x100  # TF
                self._set_thread_context(context)
        self.state = DebugState.STEPPING
        return {"status": "stepping"}

    def step_over(self):
        """Step over calls"""
        # Simple: set temp bp on next instruction after current
        return self.step_into()

    def step_out(self):
        """Run until return"""
        # Set bp at return address
        return {"status": "step_out_armed"}

    def continue_execution(self):
        if IS_WIN and hasattr(self, "handle"):
            kernel32.ContinueDebugEvent(
                getattr(self, "_current_event", 0),
                getattr(self, "_current_thread", 0),
                0x00010002  # DBG_CONTINUE
            )
        self.state = DebugState.RUNNING
        return {"status": "continued"}

    # ============================================
    # REGISTERS
    # ============================================
    def get_registers(self):
        """Get all CPU registers"""
        if not IS_WIN or not hasattr(self, "handle"):
            return {}

        class CONTEXT(ctypes.Structure):
            _fields_ = [
                ("ContextFlags", wintypes.DWORD),
                ("Dr0", ctypes.c_void_p), ("Dr1", ctypes.c_void_p),
                ("Dr2", ctypes.c_void_p), ("Dr3", ctypes.c_void_p),
                ("Dr6", ctypes.c_void_p), ("Dr7", ctypes.c_void_p),
                ("Rax", ctypes.c_void_p), ("Rcx", ctypes.c_void_p),
                ("Rdx", ctypes.c_void_p), ("Rbx", ctypes.c_void_p),
                ("Rsp", ctypes.c_void_p), ("Rbp", ctypes.c_void_p),
                ("Rsi", ctypes.c_void_p), ("Rdi", ctypes.c_void_p),
                ("R8", ctypes.c_void_p), ("R9", ctypes.c_void_p),
                ("R10", ctypes.c_void_p), ("R11", ctypes.c_void_p),
                ("R12", ctypes.c_void_p), ("R13", ctypes.c_void_p),
                ("R14", ctypes.c_void_p), ("R15", ctypes.c_void_p),
                ("Rip", ctypes.c_void_p),
            ]
        # Simplified — full CONTEXT needs more fields
        return self.registers

    def set_register(self, name, value):
        self.registers[name] = value
        return {"set": name, "value": hex(value)}

    # ============================================
    # MEMORY
    # ============================================
    def _read_memory(self, addr, size):
        """Read from debuggee"""
        if not IS_WIN:
            return b""
        buf = ctypes.create_string_buffer(size)
        read = ctypes.c_size_t(0)
        kernel32.ReadProcessMemory(
            self.handle, ctypes.c_void_p(addr),
            buf, size, ctypes.byref(read)
        )
        return buf.raw[:read.value]

    def _write_memory(self, addr, data):
        """Write to debuggee"""
        if not IS_WIN:
            return False
        written = ctypes.c_size_t(0)
        return bool(kernel32.WriteProcessMemory(
            self.handle, ctypes.c_void_p(addr),
            data, len(data), ctypes.byref(written)
        ))

    def read_memory(self, addr, size):
        return self._read_memory(addr, size)

    def write_memory(self, addr, data):
        return self._write_memory(addr, data)

    # ============================================
    # CONTEXT (simplified)
    # ============================================
    def _get_thread_context(self):
        return None

    def _set_thread_context(self, ctx):
        pass

    # ============================================
    # EVENT LOOP
    # ============================================
    def wait_for_event(self, timeout=1000):
        """Wait for a debug event"""
        if not IS_WIN:
            return None
        # Simplified — full implementation needs DEBUG_EVENT struct
        return None

    # ============================================
    # CALLBACKS
    # ============================================
    def on(self, event, callback):
        if event in self.callbacks:
            self.callbacks[event].append(callback)

    def _trigger(self, event, *args):
        for cb in self.callbacks.get(event, []):
            try:
                cb(*args)
            except Exception:
                pass

    # ============================================
    # INFO
    # ============================================
    def report(self):
        return {
            "state": self.state.value,
            "pid": self.pid,
            "breakpoints": len(self.breakpoints),
            "hardware_bps": len(self.hardware_bps),
            "watchpoints": len(self.watchpoints),
            "log_entries": len(self.log),
        }
