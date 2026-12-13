"""
idc module - IDA Pro 9.4 compatibility
"""
import sys
from pathlib import Path

# Get context
try:
    from . import CONTEXT
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from __init__ import CONTEXT


# ============================================
# CONSTANTS
# ============================================
BADADDR = 0xFFFFFFFFFFFFFFFF
BADSEL = 0xFFFFFFFFFFFFFFFF
BADNODE = 0xFFFFFFFFFFFFFFFF

# Name flags
SN_CHECK = 0x0001
SN_NOCHECK = 0x0000
SN_PUBLIC = 0x0002
SN_NON_PUBLIC = 0x0004
SN_WEAK = 0x0008
SN_NON_WEAK = 0x0010
SN_AUTO = 0x0020
SN_NON_AUTO = 0x0040
SN_NOLIST = 0x0080
SN_NOWARN = 0x0100
SN_LOCAL = 0x0200

# String types
STRTYPE_ASCII = 0
STRTYPE_C = 0
STRTYPE_C_16 = 1
STRTYPE_C_32 = 2
STRTYPE_LEN2 = 0
STRTYPE_LEN4 = 0x4
STRTYPE_TERMCHR = 0x8
STRTYPE_PASCAL = 0x2

# Get bytes flags
FF_IVL = 0x0100

# Function flags
FUNC_NORET = 0x0001
FUNC_FAR = 0x0002
FUNC_LIB = 0x0004
FUNC_STATIC = 0x0008
FUNC_FRAME = 0x0010
FUNC_USERFAR = 0x0020
FUNC_HIDDEN = 0x0040
FUNC_THUNK = 0x0080
FUNC_BOTTOMBP = 0x0100
FUNC_SP_READY = 0x0200
FUNC_PURGED_OK = 0x0400
FUNC_TAIL = 0x0800

# Find flags
SEARCH_DOWN = 0x0000
SEARCH_UP = 0x0001
SEARCH_NEXT = 0x0002
SEARCH_CASE = 0x0004
SEARCH_REGEX = 0x0008
SEARCH_NOBRK = 0x0010
SEARCH_NOSHOW = 0x0020
SEARCH_IDENT = 0x0080
SEARCH_BRK = 0x0100

# Segment permissions
SEGPERM_EXEC = 0x1
SEGPERM_WRITE = 0x2
SEGPERM_READ = 0x4


# ============================================
# CORE FUNCTIONS
# ============================================
def here():
    """Get current address"""
    return CONTEXT.current_addr


def get_screen_ea():
    """Alias for here()"""
    return CONTEXT.current_addr


def get_name(ea, flags=0):
    """Get name at address"""
    name = _lookup_name(ea)
    return name or ""


def get_func_name(ea):
    """Get function name containing ea"""
    name = _lookup_name(ea)
    if name:
        return name
    return f"sub_{ea:x}"


def set_name(ea, name, flags=SN_CHECK):
    """Set name at address"""
    if CONTEXT.dxg:
        # Add to symbols
        if not hasattr(CONTEXT.dxg, "_script_names"):
            CONTEXT.dxg._script_names = {}
        CONTEXT.dxg._script_names[ea] = name
        CONTEXT.dxg.symbols.append({
            "addr": hex(ea),
            "name": name,
            "type": "user",
            "source": "script",
        })
    return True


def _lookup_name(ea):
    """Look up existing name"""
    if CONTEXT.dxg:
        names = getattr(CONTEXT.dxg, "_script_names", {})
        if ea in names:
            return names[ea]
        for s in CONTEXT.dxg.symbols:
            try:
                a = int(s.get("addr", "0x0"), 16) if isinstance(s.get("addr"), str) else s.get("addr")
                if a == ea:
                    return s.get("name")
            except (ValueError, TypeError):
                pass
    return None


def get_bytes(ea, size, use_ida_bytes=0):
    """Read bytes from address"""
    scanner = CONTEXT.get_scanner()
    if not scanner:
        return None
    try:
        return scanner.read(ea, size)
    except Exception:
        return None


def get_byte(ea):
    """Read single byte"""
    data = get_bytes(ea, 1)
    if data:
        return data[0]
    return 0


def get_word(ea):
    """Read 2 bytes"""
    data = get_bytes(ea, 2)
    if data and len(data) >= 2:
        return int.from_bytes(data, "little")
    return 0


def get_dword(ea):
    """Read 4 bytes"""
    data = get_bytes(ea, 4)
    if data and len(data) >= 4:
        return int.from_bytes(data, "little")
    return 0


def get_qword(ea):
    """Read 8 bytes"""
    data = get_bytes(ea, 8)
    if data and len(data) >= 8:
        return int.from_bytes(data, "little")
    return 0


def get_strlit_contents(ea, length=-1, strtype=0):
    """Read string at address"""
    if length == -1:
        length = 256

    data = get_bytes(ea, length)
    if not data:
        return None

    if strtype == 1 or strtype == 2:
        # UTF-16
        try:
            s = data.decode("utf-16-le", "ignore")
            end = s.find("\x00")
            if end > 0:
                s = s[:end]
            return s.encode("utf-8")
        except Exception:
            return None

    # ASCII
    end = data.find(b"\x00")
    if end > 0:
        data = data[:end]
    return data


def get_string(ea, length=-1):
    """Alias"""
    return get_strlit_contents(ea, length)


def print_insn_mnem(ea):
    """Get instruction mnemonic"""
    disasm = CONTEXT.get_disasm()
    if not disasm:
        return ""
    data = get_bytes(ea, 15)
    if not data:
        return ""
    lines = disasm.disasm(data, ea, 1)
    if lines:
        parts = lines[0].split(":")
        if len(parts) > 1:
            insn = parts[1].strip().split()
            return insn[0] if insn else ""
    return ""


def print_operand(ea, n):
    """Get operand n"""
    disasm = CONTEXT.get_disasm()
    if not disasm:
        return ""
    data = get_bytes(ea, 15)
    if not data:
        return ""
    lines = disasm.disasm(data, ea, 1)
    if lines:
        parts = lines[0].split(":")
        if len(parts) > 1:
            insn = parts[1].strip().split(None, 1)
            if len(insn) > 1:
                ops = [o.strip() for o in insn[1].split(",")]
                if n < len(ops):
                    return ops[n]
    return ""


def generate_disasm_line(ea, flags=0):
    """Generate full disasm line"""
    disasm = CONTEXT.get_disasm()
    if not disasm:
        return f"0x{ea:x}: ???"
    data = get_bytes(ea, 15)
    if not data:
        return f"0x{ea:x}: ???"
    lines = disasm.disasm(data, ea, 1)
    return lines[0] if lines else f"0x{ea:x}: ???"


def jumpto(ea, opnum=-1, uijmp_flags=0):
    """Jump to address"""
    CONTEXT.current_addr = ea
    # Notify window
    if CONTEXT.dxg and hasattr(CONTEXT.dxg, "_gui_window"):
        CONTEXT.dxg._gui_window.navigate_to(ea)
    return True


def Jump(ea):
    """Legacy alias"""
    return jumpto(ea)


def demangle_name(name, disable_mask):
    """Demangle C++ name"""
    try:
        from core.ghidra_methods.demangler import Demangler
        d = Demangler()
        return d.demangle(name)
    except Exception:
        return None


def next_head(ea, maxea=BADADDR):
    """Next instruction"""
    disasm = CONTEXT.get_disasm()
    if not disasm:
        return BADADDR
    data = get_bytes(ea, 15)
    if not data:
        return BADADDR
    lines = disasm.disasm(data, ea, 1)
    if lines:
        parts = lines[0].split(":")
        try:
            addr_part = parts[0].strip()
            next_ea = int(addr_part, 16)
            # Skip past this instruction
            for i in range(1, len(data) + 1):
                if disasm.disasm(data[i:i+15], ea + i, 1):
                    return ea + i
        except Exception:
            pass
    return ea + 4


def prev_head(ea, minea=0):
    """Previous instruction"""
    for i in range(1, 16):
        if ea - i < minea:
            break
        if get_bytes(ea - i, 1):
            disasm = CONTEXT.get_disasm()
            if disasm:
                lines = disasm.disasm(get_bytes(ea - i, 15), ea - i, 1)
                if lines:
                    return ea - i
    return BADADDR


def get_func(ea):
    """Get function containing ea"""
    # Look in symbols
    if CONTEXT.dxg:
        for s in CONTEXT.dxg.symbols:
            try:
                a = int(s.get("addr", "0x0"), 16) if isinstance(s.get("addr"), str) else s.get("addr")
                if a <= ea < a + 0x10000:
                    return a
            except (ValueError, TypeError):
                pass
    return BADADDR


def get_func_attr(ea, attr):
    """Get function attribute"""
    return None


def get_segm_name(ea):
    """Get segment name"""
    scanner = CONTEXT.get_scanner()
    if not scanner:
        return ""
    try:
        for r in scanner.list_regions():
            if r["start"] <= ea < r["start"] + r["size"]:
                return r.get("path", "")
    except Exception:
        pass
    return ""


def get_segm_start(ea):
    """Get segment start"""
    scanner = CONTEXT.get_scanner()
    if not scanner:
        return BADADDR
    try:
        for r in scanner.list_regions():
            if r["start"] <= ea < r["start"] + r["size"]:
                return r["start"]
    except Exception:
        pass
    return BADADDR


def get_segm_end(ea):
    """Get segment end"""
    scanner = CONTEXT.get_scanner()
    if not scanner:
        return BADADDR
    try:
        for r in scanner.list_regions():
            if r["start"] <= ea < r["start"] + r["size"]:
                return r["start"] + r["size"]
    except Exception:
        pass
    return BADADDR


def get_inf_attr(attr):
    """Get info attribute"""
    return None


def get_kernel_version():
    """Fake IDA version"""
    return "9.4"


def msg(text):
    """Print message"""
    if CONTEXT.dxg and hasattr(CONTEXT.dxg, "_gui_window"):
        CONTEXT.dxg._gui_window.log(text)
    else:
        print(text)


def warning(text):
    """Warning message"""
    msg(f"[!] {text}")


def error(text):
    """Error message"""
    msg(f"[X] {text}")


def ask_str(default, prompt):
    """Ask for string input"""
    return default


def ask_int(default, prompt):
    """Ask for int input"""
    return default


def ask_yn(default, prompt):
    """Ask yes/no"""
    return default


def refresh_idaview():
    """Refresh views"""
    pass


def auto_wait():
    """Wait for auto-analysis"""
    return True
