"""
idaapi module - IDA Pro 9.4 compatibility
"""
import sys
from pathlib import Path

try:
    from . import CONTEXT
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from __init__ import CONTEXT


# Constants
BADADDR = 0xFFFFFFFFFFFFFFFF
BADADDR32 = 0xFFFFFFFF
PLUGIN_MOD = 0x0001
PLUGIN_DRAW = 0x0002
PLUGIN_SEG = 0x0004
PLUGIN_UNL = 0x0008
PLUGIN_HIDE = 0x0010
PLUGIN_DBG = 0x0020
PLUGIN_PROC = 0x0040
PLUGIN_FIX = 0x0080
PLUGIN_MULTI = 0x0100
PLUGIN_SKIP = 0x0000
PLUGIN_OK = 0x0001


class plugin_t:
    """Base plugin class"""
    flags = 0
    comment = ""
    help = ""
    wanted_name = ""
    wanted_hotkey = ""

    def init(self):
        return PLUGIN_SKIP

    def run(self, arg):
        pass

    def term(self):
        pass


class plugmod_t:
    """Base plugmod class"""
    pass


class action_desc_t:
    """Action descriptor"""
    def __init__(self, name, label, handler, shortcut=None, tooltip=None, icon=-1):
        self.name = name
        self.label = label
        self.handler = handler
        self.shortcut = shortcut
        self.tooltip = tooltip
        self.icon = icon


class action_handler_t:
    """Action handler base"""
    def activate(self, ctx):
        return 1

    def update(self, ctx):
        return 0


AST_ENABLE_ALWAYS = 1
AST_DISABLE_ALWAYS = 0
SETMENU_APP = 1


def register_action(action):
    """Register action"""
    return True


def attach_action_to_menu(menu_path, action_name, flags=0):
    """Attach action to menu"""
    return True


def msg(text):
    """Print message"""
    if CONTEXT.dxg and hasattr(CONTEXT.dxg, "_gui_window"):
        CONTEXT.dxg._gui_window.log(text)
    else:
        print(text)


def warning(text):
    """Warning"""
    msg(f"[!] {text}")


def error(text):
    """Error"""
    msg(f"[X] {text}")


def info(text):
    """Info"""
    msg(text)


class PluginForm:
    """Plugin form base class"""
    def __init__(self):
        self.parent = None

    def OnCreate(self, form):
        pass

    def OnClose(self, form):
        pass

    def Show(self, title, options=0):
        return 1

    def Close(self, options=0):
        pass

    @staticmethod
    def FormToPyQtWidget(form):
        return None


WOPN_PERSIST = 1


def get_kernel_version():
    """Return IDA version"""
    return "9.4"


def set_ida_state(state):
    pass


def is_idaq():
    """Is IDA Qt version"""
    return True


class ida_idaapi:
    """Namespace"""
    BADADDR = BADADDR
