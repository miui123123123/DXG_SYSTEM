"""
Pointer Scanner - Find pointer chains like Cheat Engine
"""
import struct
from collections import defaultdict


class PointerScanner:
    def __init__(self, scanner):
        self.scanner = scanner
        self.pointers = defaultdict(list)  # value -> [addresses pointing to it]

    def build_pointer_map(self, max_regions=50, max_size=64*1024*1024):
        """Scan all regions for pointers"""
        total = 0
        for region in self.scanner.list_regions(max_size=max_size)[:max_regions]:
            data = self.scanner.read(region["start"], region["size"])
            base = region["start"]
            # Scan aligned 8-byte values
            for i in range(0, len(data) - 8, 8):
                val = struct.unpack("<Q", data[i:i+8])[0]
                if 0x10000 < val < 0x7FFFFFFFFFFF:  # valid ptr range
                    self.pointers[val].append(base + i)
                    total += 1
                    if total > 5_000_000:
                        return total
        return total

    def find_chains(self, target_addr, max_depth=5, max_results=50):
        """Find pointer chains to a target"""
        chains = []
        current_level = {target_addr: [[]]}

        for depth in range(max_depth):
            next_level = {}
            for addr, paths in current_level.items():
                if addr not in self.pointers:
                    continue
                for ptr_addr in self.pointers[addr]:
                    for path in paths:
                        new_path = [(ptr_addr, 0)] + path
                        if ptr_addr not in next_level:
                            next_level[ptr_addr] = []
                        next_level[ptr_addr].append(new_path)
                        chains.append(new_path)
                        if len(chains) >= max_results:
                            return chains
            current_level = next_level
            if not current_level:
                break
        return chains

    def find_value_pointers(self, value, value_type="int32"):
        """Find addresses holding a value, then pointers to those"""
        fmt = {"int32": "<i", "int64": "<q", "float": "<f", "double": "<d"}.get(value_type, "<i")
        size = struct.calcsize(fmt)
        targets = []

        for region in self.scanner.list_regions(max_size=16*1024*1024)[:30]:
            data = self.scanner.read(region["start"], region["size"])
            for i in range(0, len(data) - size):
                try:
                    v = struct.unpack(fmt, data[i:i+size])[0]
                    if abs(v - value) < 0.001:
                        targets.append(region["start"] + i)
                except Exception:
                    pass

        return {
            "value": value,
            "type": value_type,
            "found_at": [hex(t) for t in targets[:20]],
            "count": len(targets),
        }
