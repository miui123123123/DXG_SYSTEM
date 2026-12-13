"""ida_name module"""
try:
    from . import idc
except ImportError:
    import idc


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


def set_name(ea, name, flags=SN_CHECK):
    return idc.set_name(ea, name, flags)


def get_name(ea, flags=0):
    return idc.get_name(ea, flags)


def get_ea_name(ea, flags=0):
    return idc.get_name(ea, flags)


def validate_name(name):
    """Check if name is valid"""
    if not name:
        return False
    return name[0].isalpha() or name[0] == "_"
