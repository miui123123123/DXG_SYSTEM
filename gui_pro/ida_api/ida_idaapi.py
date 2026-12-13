"""ida_idaapi module"""

BADADDR = 0xFFFFFFFFFFFFFFFF
BADADDR32 = 0xFFFFFFFF

PLUGIN_UNL = 0x0008
PLUGIN_MULTI = 0x0100
PLUGIN_SKIP = 0x0000
PLUGIN_OK = 0x0001
PLUGIN_KEEP = 0x0002


class plugin_t:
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
    pass


def get_kernel_version():
    return "9.4"
