"""
RTTI Decoder - Extracts C++ class names from vftables
يعتمد على تقنية Binary Ninja Itanium C++ ABI
"""
import struct
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))


class RTTIDecoder:
    """Decode MSVC RTTI (PE) or Itanium RTTI (ELF)"""

    def __init__(self, scanner, is_pe=True):
        self.scanner = scanner
        self.is_pe = is_pe
        self.classes = []

    def scan_msvc_rtti(self):
        """
        MSVC RTTI structure (PE):
        - vftable (RTTICompleteObjectLocator*)
        - COL: signature (0x0), offset, cdOffset, pTypeDescriptor,
               pClassDescriptor, pSelf
        """
        # TypeDescriptor signature
        TD_SIG = 0x00000001
        COL_SIG = 0x00000000

        results = []
        for region in self.scanner.list_regions():
            data = self.scanner.read(region["start"], min(region["size"], 8*1024*1024))
            if len(data) < 32:
                continue

            # Scan for TypeDescriptor signature: 01 00 00 00
            for i in range(0, len(data) - 32, 4):
                if struct.unpack("<I", data[i:i+4])[0] != TD_SIG:
                    continue
                # After sig: 2 bytes unused, 2 bytes name length
                if i + 8 > len(data):
                    continue
                name_len = struct.unpack("<H", data[i+6:i+8])[0]
                if not (2 < name_len < 200):
                    continue
                # Name follows
                name_bytes = data[i+8:i+8+name_len]
                # Decode: skip ".\0" prefix and "?\0" suffix
                try:
                    name = name_bytes.decode("ascii", "ignore")
                    name = name.replace("\x00", "").replace(".?AV", "").replace(".?AU", "").rstrip("@@")
                    if name and len(name) > 1:
                        results.append({
                            "addr": hex(region["start"] + i),
                            "name": name,
                            "type": "MSVC_TypeDescriptor",
                        })
                except Exception:
                    pass

        self.classes = results[:2000]
        return self.classes

    def scan_itanium_rtti(self):
        """
        Itanium C++ ABI RTTI (ELF):
        - vtable[-1] = typeinfo pointer
        - typeinfo: vtable ptr, name ptr, flags
        - name: mangled (e.g., _ZTVN3FooE)
        """
        results = []
        # _ZTVN = vtable, _ZTIN = typeinfo, _ZTSN = name
        for region in self.scanner.list_regions():
            data = self.scanner.read(region["start"], min(region["size"], 4*1024*1024))
            if len(data) < 32:
                continue

            for m in self._iter_strings(data):
                if b"_ZTVN" in m or b"_ZTIN" in m or b"_ZTSN" in m:
                    try:
                        s = m.decode("ascii", "ignore")
                        demangled = self._demangle_itanium(s)
                        results.append({
                            "addr": hex(region["start"]),
                            "mangled": s,
                            "demangled": demangled,
                            "type": "Itanium_RTTI",
                        })
                    except Exception:
                        pass

        self.classes = results[:2000]
        return self.classes

    def _iter_strings(self, data, min_len=4):
        """Simple string iterator"""
        i = 0
        while i < len(data):
            j = i
            while j < len(data) and 0x20 <= data[j] < 0x7F:
                j += 1
            if j - i >= min_len:
                yield data[i:j]
            i = j + 1

    def _demangle_itanium(self, mangled):
        """Simple Itanium C++ demangler (basic)"""
        try:
            import subprocess
            result = subprocess.run(
                ["c++filt", mangled],
                capture_output=True, text=True, timeout=2
            )
            return result.stdout.strip()
        except Exception:
            # Fallback: basic parsing
            if mangled.startswith("_ZTVN"):
                return "vtable for " + mangled[5:].rstrip("E")
            elif mangled.startswith("_ZTIN"):
                return "typeinfo for " + mangled[5:].rstrip("E")
            elif mangled.startswith("_ZTSN"):
                return "typeinfo name for " + mangled[5:].rstrip("E")
            return mangled

    def scan_vtables(self):
        """
        Scan for vftables:
        - Arrays of code pointers in .rdata / .data
        - Preceded by RTTI pointer
        """
        results = []
        for region in self.scanner.list_regions():
            if "rdata" not in region.get("path", "").lower() and "data" not in region.get("path", "").lower():
                continue
            data = self.scanner.read(region["start"], min(region["size"], 4*1024*1024))
            if len(data) < 64:
                continue

            # Walk in 8-byte steps, find sequences of valid code pointers
            ptr_size = 8
            i = 0
            while i < len(data) - ptr_size * 4:
                ptrs = []
                j = i
                while j < len(data) - ptr_size:
                    val = struct.unpack("<Q", data[j:j+ptr_size])[0]
                    # Check if value is a reasonable code address
                    if 0x10000 < val < 0x7FFFFFFFFFFF:
                        ptrs.append(val)
                        j += ptr_size
                    else:
                        break
                if len(ptrs) >= 3:
                    results.append({
                        "addr": hex(region["start"] + i),
                        "count": len(ptrs),
                        "targets": [hex(p) for p in ptrs[:10]],
                    })
                    i = j + ptr_size
                else:
                    i += ptr_size

        self.vtables = results[:500]
        return self.vtables

    def report(self):
        return {
            "classes": self.classes,
            "vtables": self.vtables,
            "count_classes": len(self.classes),
            "count_vtables": len(self.vtables),
        }
