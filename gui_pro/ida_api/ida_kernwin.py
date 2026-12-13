"""ida_kernwin module"""
import sys
from pathlib import Path

try:
    from . import CONTEXT
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from __init__ import CONTEXT


def jumpto(ea, opnum=-1, uijmp_flags=0):
    """Jump to address"""
    CONTEXT.current_addr = ea
    if CONTEXT.dxg and hasattr(CONTEXT.dxg, "_gui_window"):
        CONTEXT.dxg._gui_window.navigate_to(ea)
    return True


def msg(text):
    """Print to output"""
    if CONTEXT.dxg and hasattr(CONTEXT.dxg, "_gui_window"):
        CONTEXT.dxg._gui_window.log(text)
    else:
        print(text)


def warning(text):
    msg(f"[!] {text}")


def error(text):
    msg(f"[X] {text}")


def info(text):
    msg(text)


def ask_str(default, prompt):
    return default


def ask_int(default, prompt):
    return default


def ask_yn(default, prompt):
    return default


def get_screen_ea():
    return CONTEXT.current_addr


WOPN_PERSIST = 1


class PluginForm:
    def __init__(self):
        pass
    def OnCreate(self, form):
        pass
    def Show(self, title, options=0):
        return 1
    @staticmethod
    def FormToPyQtWidget(form):
        return None
