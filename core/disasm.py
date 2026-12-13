"""Disassembler using Capstone"""
try:
    from capstone import Cs, CS_ARCH_X86, CS_MODE_64
    HAS_CAPSTONE = True
except ImportError:
    HAS_CAPSTONE = False


class Disassembler:
    def __init__(self):
        self.cs = Cs(CS_ARCH_X86, CS_MODE_64) if HAS_CAPSTONE else None
        if self.cs:
            self.cs.detail = False

    def disasm(self, code, addr=0, count=50):
        if not self.cs:
            return ["[!] Capstone not installed"]
        out = []
        for i in self.cs.disasm(code, addr):
            out.append(f"0x{i.address:x}:  {i.mnemonic}\t{i.op_str}")
            if len(out) >= count:
                break
        return out
