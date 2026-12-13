"""
Value Scanner - Cheat Engine style value search
"""
import struct


class ValueScanner:
    def __init__(self, scanner):
        self.scanner = scanner
        self.results = []

    TYPES = {
        "int8":   ("<b", 1),
        "int16":  ("<h", 2),
        "int32":  ("<i", 4),
        "int64":  ("<q", 8),
        "uint8":  ("<B", 1),
        "uint16": ("<H", 2),
        "uint32": ("<I", 4),
        "uint64": ("<Q", 8),
        "float":  ("<f", 4),
        "double": ("<d", 8),
        "bytes":  (None, None),
        "string": (None, None),
    }

    def scan(self, value, value_type="int32", max_regions=50):
        """Initial scan"""
        fmt, size = self.TYPES.get(value_type, ("<i", 4))
        results = []

        for region in self.scanner.list_regions(max_size=64*1024*1024)[:max_regions]:
            data = self.scanner.read(region["start"], region["size"])
            base = region["start"]

            if value_type == "string":
                try:
                    needle = value.encode("utf-8")
                    idx = 0
                    while True:
                        idx = data.find(needle, idx)
                        if idx < 0:
                            break
                        results.append({
                            "addr": base + idx,
                            "value": value,
                            "region": region["path"],
                        })
                        idx += 1
                        if len(results) > 10000:
                            break
                except Exception:
                    pass
            elif value_type == "bytes":
                try:
                    needle = bytes.fromhex(value.replace(" ", ""))
                    idx = 0
                    while True:
                        idx = data.find(needle, idx)
                        if idx < 0:
                            break
                        results.append({"addr": base + idx, "region": region["path"]})
                        idx += 1
                        if len(results) > 10000:
                            break
                except Exception:
                    pass
            else:
                try:
                    needle = struct.pack(fmt, value)
                    idx = 0
                    while True:
                        idx = data.find(needle, idx)
                        if idx < 0:
                            break
                        results.append({
                            "addr": base + idx,
                            "value": value,
                            "region": region["path"],
                        })
                        idx += 1
                        if len(results) > 10000:
                            break
                except struct.error:
                    return []

        self.results = results
        return results

    def filter(self, new_value, value_type="int32"):
        """Next scan - filter existing results"""
        fmt, _ = self.TYPES.get(value_type, ("<i", 4))
        try:
            needle = struct.pack(fmt, new_value)
        except struct.error:
            return []

        filtered = []
        for r in self.results:
            data = self.scanner.read(r["addr"], len(needle))
            if data == needle:
                filtered.append(r)
        self.results = filtered
        return filtered

    def get_results(self):
        return self.results

    def clear(self):
        self.results = []
