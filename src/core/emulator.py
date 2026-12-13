"""
Emulator - Unicorn-based CPU emulation
"""
try:
    from unicorn import Uc, UC_ARCH_X86, UC_MODE_64, UC_HOOK_CODE, UC_HOOK_MEM_READ, UC_HOOK_MEM_WRITE
    from unicorn.x86_const import *
    HAS_UNICORN = True
except ImportError:
    HAS_UNICORN = False


class Emulator:
    def __init__(self):
        self.uc = None
        self.trace = []
        self.memory_maps = []

    def available(self):
        return HAS_UNICORN

    def setup(self, code_addr=0x400000, code_size=0x100000,
              stack_addr=0x7fff0000, stack_size=0x100000,
              heap_addr=0x10000000, heap_size=0x1000000):
        """Setup an emulator instance"""
        if not HAS_UNICORN:
            return {"error": "unicorn not installed"}

        self.uc = Uc(UC_ARCH_X86, UC_MODE_64)

        # Map regions
        self.uc.mem_map(code_addr, code_size)
        self.uc.mem_map(stack_addr, stack_size)
        self.uc.mem_map(heap_addr, heap_size)

        # Setup stack
        self.uc.reg_write(UC_X86_REG_RSP, stack_addr + stack_size - 0x1000)
        self.uc.reg_write(UC_X86_REG_RBP, stack_addr + stack_size - 0x1000)

        self.code_addr = code_addr
        self.stack_addr = stack_addr
        self.heap_addr = heap_addr

        return {
            "code": hex(code_addr),
            "stack": hex(stack_addr),
            "heap": hex(heap_addr),
        }

    def write_code(self, addr, code_bytes):
        """Write code into emulator memory"""
        if not self.uc:
            return
        self.uc.mem_write(addr, code_bytes)

    def read_mem(self, addr, size):
        if not self.uc:
            return b""
        try:
            return self.uc.mem_read(addr, size)
        except Exception:
            return b""

    def write_mem(self, addr, data):
        if not self.uc:
            return
        try:
            self.uc.mem_write(addr, data)
        except Exception:
            pass

    def set_register(self, name, value):
        if not self.uc:
            return
        reg_const = getattr(__import__("unicorn.x86_const", fromlist=[name]),
                            f"UC_X86_REG_{name.upper()}", None)
        if reg_const is not None:
            self.uc.reg_write(reg_const, value)

    def get_register(self, name):
        if not self.uc:
            return 0
        reg_const = getattr(__import__("unicorn.x86_const", fromlist=[name]),
                            f"UC_X86_REG_{name.upper()}", None)
        if reg_const is not None:
            return self.uc.reg_read(reg_const)
        return 0

    def emulate(self, start, end, timeout=10, count=10000):
        """Emulate code from start to end"""
        if not self.uc:
            return {"error": "not setup"}

        self.trace = []
        hits = [0]

        def hook_code(uc, address, size, user_data):
            hits[0] += 1
            try:
                code = uc.mem_read(address, size)
                asm = code.hex()
                self.trace.append({
                    "addr": hex(address),
                    "size": size,
                    "bytes": asm,
                })
            except Exception:
                pass
            if hits[0] > count:
                uc.emu_stop()

        self.uc.hook_add(UC_HOOK_CODE, hook_code)

        try:
            self.uc.emu_start(start, end, timeout=timeout * 1000000, count=count)
            return {"status": "ok", "instructions": hits[0]}
        except Exception as e:
            return {"status": "error", "error": str(e), "instructions": hits[0]}

    def export_trace(self, path):
        import json
        from pathlib import Path
        Path(path).write_text(json.dumps(self.trace, indent=2), encoding="utf-8")
        return path
