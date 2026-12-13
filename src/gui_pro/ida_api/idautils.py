"""
idautils module - IDA Pro 9.4 compatibility
"""
import sys
from pathlib import Path

try:
    from . import CONTEXT
    from . import idc
except ImportError:
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    from __init__ import CONTEXT
    import idc


def Functions(start=None, end=None):
    """Iterate over all functions"""
    if CONTEXT.dxg:
        for s in CONTEXT.dxg.symbols:
            try:
                a = int(s.get("addr", "0x0"), 16) if isinstance(s.get("addr"), str) else s.get("addr")
                if start is not None and a < start:
                    continue
                if end is not None and a >= end:
                    continue
                yield a
            except (ValueError, TypeError):
                pass


def Names():
    """Iterate over all names"""
    if CONTEXT.dxg:
        for s in CONTEXT.dxg.symbols:
            try:
                a = int(s.get("addr", "0x0"), 16) if isinstance(s.get("addr"), str) else s.get("addr")
                yield (a, s.get("name", ""))
            except (ValueError, TypeError):
                pass


def Segments():
    """Iterate over all segments"""
    scanner = CONTEXT.get_scanner()
    if scanner:
        for r in scanner.list_regions():
            yield r["start"]


def Heads(start, end):
    """Iterate over instruction heads"""
    ea = start
    while ea < end:
        yield ea
        next_ea = idc.next_head(ea, end)
        if next_ea == idc.BADADDR or next_ea <= ea:
            break
        ea = next_ea


def CodeRefsTo(ea, flow):
    """Get code references to ea"""
    return []


def DataRefsTo(ea):
    """Get data references to ea"""
    return []


def CodeRefsFrom(ea, flow):
    """Get code references from ea"""
    return []


def DataRefsFrom(ea):
    """Get data references from ea"""
    return []


def XrefsTo(ea, flags=0):
    """Get all xrefs to ea"""
    return []


def XrefsFrom(ea, flags=0):
    """Get all xrefs from ea"""
    return []


def GetFunctionName(ea):
    """Get function name"""
    return idc.get_func_name(ea)


def GetFuncOffset(ea):
    """Get function offset"""
    func = idc.get_func(ea)
    if func != idc.BADADDR:
        return f"{idc.get_func_name(func)}+{ea - func:x}"
    return f"{ea:x}"


class Strings:
    """IDA Strings class"""
    def __init__(self):
        self._strings = []
        self._setup_done = False

    def setup(self, strtypes=[0], minlen=4):
        """Setup strings scan"""
        self._strings = []
        scanner = CONTEXT.get_scanner()
        if not scanner:
            self._setup_done = True
            return

        import re
        for r in scanner.list_regions(max_size=16*1024*1024)[:30]:
            try:
                data = scanner.read(r["start"], min(r["size"], 4*1024*1024))
                for m in re.finditer(rb"[\x20-\x7E]{%d,256}" % minlen, data):
                    class StrItem:
                        def __init__(self, ea, s, length):
                            self.ea = ea
                            self._str = s
                            self.length = length
                        def __str__(self):
                            return self._str
                        def __repr__(self):
                            return self._str
                    self._strings.append(
                        StrItem(r["start"] + m.start(), m.group().decode("ascii", "ignore"), len(m.group()))
                    )
                    if len(self._strings) > 10000:
                        break
            except Exception:
                pass

        self._setup_done = True

    def __iter__(self):
        return iter(self._strings)

    def __len__(self):
        return len(self._strings)
