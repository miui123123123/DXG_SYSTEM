"""
IDA Pro 9.4 API - Full compatibility layer for DXG
Usage: import idc, idaapi, idautils (etc.) in any script
"""
import sys
from pathlib import Path

# Make IDA modules importable
_THIS_DIR = Path(__file__).resolve().parent
if str(_THIS_DIR) not in sys.path:
    sys.path.insert(0, str(_THIS_DIR))

# Context - set by DXG when attached
class IDAContext:
    """Holds the current DXG instance for API calls"""
    dxg = None
    current_addr = 0
    binary_name = ""

    @classmethod
    def set_dxg(cls, dxg_instance):
        cls.dxg = dxg_instance

    @classmethod
    def get_scanner(cls):
        if cls.dxg and getattr(cls.dxg, "scanner", None):
            return cls.dxg.scanner
        return None

    @classmethod
    def get_disasm(cls):
        if cls.dxg and getattr(cls.dxg, "dis", None):
            return cls.dxg.dis
        return None


CONTEXT = IDAContext()
