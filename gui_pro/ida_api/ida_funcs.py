"""ida_funcs module"""
import sys
from pathlib import Path

try:
    from . import CONTEXT
    from . import idc
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from __init__ import CONTEXT
    import idc


class func_t:
    def __init__(self, start_ea=0, end_ea=0):
        self.start_ea = start_ea
        self.end_ea = end_ea
        self.flags = 0


def get_func(ea):
    """Get function at ea"""
    func_ea = idc.get_func(ea)
    if func_ea == idc.BADADDR:
        return None
    f = func_t(func_ea, func_ea + 0x1000)
    return f


def get_func_name(ea):
    return idc.get_func_name(ea)


def add_func(start, end=0):
    return True


def del_func(ea):
    return True


def get_func_flags(ea):
    return 0


def set_func_flags(ea, flags):
    return True
