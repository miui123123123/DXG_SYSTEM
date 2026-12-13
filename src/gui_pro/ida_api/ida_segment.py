"""ida_segment module"""
try:
    from . import idc
except ImportError:
    import idc


class segment_t:
    def __init__(self, start_ea=0, end_ea=0, name=""):
        self.start_ea = start_ea
        self.end_ea = end_ea
        self.name = name


def get_segm_by_name(name):
    """Find segment by name"""
    return None


def getseg(ea):
    """Get segment at ea"""
    start = idc.get_segm_start(ea)
    end = idc.get_segm_end(ea)
    if start != idc.BADADDR:
        s = segment_t(start, end, idc.get_segm_name(ea))
        return s
    return None


def get_segm_name(seg):
    return seg.name if seg else ""


def get_segm_start(ea):
    return idc.get_segm_start(ea)


def get_segm_end(ea):
    return idc.get_segm_end(ea)
