"""ida_lines module"""


def get_sourcefile(ea):
    """Get source file from debug info"""
    return None


def generate_disasm_line(ea, flags=0):
    """Generate disasm line"""
    try:
        from . import idc
    except ImportError:
        import idc
    return idc.generate_disasm_line(ea, flags)
