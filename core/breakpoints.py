"""
Breakpoints - x64dbg style (software, hardware, conditional, memory)
"""
from dataclasses import dataclass, field
from enum import Enum


class BPType(Enum):
    SOFTWARE = "software"
    HARDWARE_EXEC = "hw_exec"
    HARDWARE_WRITE = "hw_write"
    HARDWARE_READ = "hw_read"
    MEMORY = "memory"


@dataclass
class Breakpoint:
    addr: int
    kind: BPType
    size: int = 1
    condition: str = ""
    hit_count: int = 0
    enabled: bool = True
    comment: str = ""


class BreakpointManager:
    def __init__(self, frida_engine=None):
        self.frida = frida_engine
        self.breakpoints = []
        self.log = []

    def set_software_bp(self, addr, condition="", comment=""):
        bp = Breakpoint(addr=addr, kind=BPType.SOFTWARE,
                        condition=condition, comment=comment)
        self.breakpoints.append(bp)
        return bp

    def set_hardware_exec_bp(self, addr, comment=""):
        bp = Breakpoint(addr=addr, kind=BPType.HARDWARE_EXEC, comment=comment)
        self.breakpoints.append(bp)
        return bp

    def set_memory_write_bp(self, addr, size=4, comment=""):
        bp = Breakpoint(addr=addr, kind=BPType.HARDWARE_WRITE, size=size, comment=comment)
        self.breakpoints.append(bp)
        return bp

    def set_memory_read_bp(self, addr, size=4, comment=""):
        bp = Breakpoint(addr=addr, kind=BPType.HARDWARE_READ, size=size, comment=comment)
        self.breakpoints.append(bp)
        return bp

    def remove_bp(self, addr):
        self.breakpoints = [b for b in self.breakpoints if b.addr != addr]

    def enable_bp(self, addr):
        for bp in self.breakpoints:
            if bp.addr == addr:
                bp.enabled = True

    def disable_bp(self, addr):
        for bp in self.breakpoints:
            if bp.addr == addr:
                bp.enabled = False

    def all_bps(self):
        return self.breakpoints

    def export_script(self):
        """Generate Frida script for all breakpoints"""
        lines = []
        for bp in self.breakpoints:
            if not bp.enabled:
                continue
            lines.append(f"// BP @ 0x{bp.addr:x} ({bp.kind.value})")
            if bp.kind == BPType.SOFTWARE or bp.kind == BPType.HARDWARE_EXEC:
                cond = f" if ({bp.condition})" if bp.condition else ""
                lines.append(f'''Interceptor.attach(ptr("0x{bp.addr:x}"), {{
    onEnter(args) {{
        {cond}
        send({{type: "bp_hit", addr: "0x{bp.addr:x}", comment: "{bp.comment}",
               thread: this.threadId, ts: Date.now()}});
    }}
}});''')
        return "\n".join(lines)

    def load_to_frida(self):
        """Load all breakpoints into Frida"""
        if not self.frida or not self.frida.session:
            return {"error": "Frida not attached"}
        script = self.export_script()
        if not script:
            return {"error": "No enabled breakpoints"}
        return self.frida.load_custom_script(script, "breakpoints")
