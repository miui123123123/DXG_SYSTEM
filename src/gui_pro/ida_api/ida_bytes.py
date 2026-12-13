"""ida_bytes module"""
import sys
from pathlib import Path

try:
    from . import CONTEXT
    from . import idc
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from __init__ import CONTEXT
    import idc


def get_bytes(ea, size, use_ida_bytes=0):
    return idc.get_bytes(ea, size)


def get_byte(ea):
    return idc.get_byte(ea)


def get_word(ea):
    return idc.get_word(ea)


def get_dword(ea):
    return idc.get_dword(ea)


def get_qword(ea):
    return idc.get_qword(ea)


def patch_byte(ea, value):
    """Patch a byte in memory"""
    if CONTEXT.dxg and hasattr(CONTEXT.dxg, "_patches"):
        CONTEXT.dxg._patches.append({"ea": ea, "value": value})
    return True


def patch_bytes(ea, data):
    """Patch bytes"""
    if CONTEXT.dxg and hasattr(CONTEXT.dxg, "_patches"):
        CONTEXT.dxg._patches.append({"ea": ea, "data": data})
    return True


def is_loaded(ea):
    """Check if address is loaded"""
    return idc.get_bytes(ea, 1) is not None


def is_mapped(ea):
    """Check if address is mapped"""
    return is_loaded(ea)
