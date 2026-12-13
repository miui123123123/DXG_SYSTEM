"""Shellcode Generator"""
import struct


class ShellcodeGen:
    """Generate x64 shellcode templates"""

    def nop_sled(self, size=64):
        return b"\x90" * size

    def call_rax(self):
        return bytes.fromhex("ffd0")  # call rax

    def jmp_rax(self):
        return bytes.fromhex("ffe0")

    def int3(self):
        return b"\xcc"

    def ret(self):
        return b"\xc3"

    def infinite_loop(self):
        return bytes.fromhex("ebfe")

    def xor_decoder(self, key=0x41):
        """XOR decoder stub"""
        return bytes([0x48, 0x31, 0xc9])  # xor rcx, rcx
        # (simplified)

    def mov_rax_imm(self, value):
        """mov rax, <imm64>"""
        return b"\x48\xb8" + struct.pack("<Q", value)

    def generate(self, template_name, **kwargs):
        """Generate named template"""
        method = getattr(self, template_name, None)
        if method:
            return method(**kwargs)
        return None

    def list_templates(self):
        return ["nop_sled", "call_rax", "jmp_rax", "int3", "ret",
                "infinite_loop", "mov_rax_imm"]
