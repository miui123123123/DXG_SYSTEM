"""
Fast Analyzer — Multi-threaded, SIMD-like analysis
"""
import time
import struct
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from collections import defaultdict

from .cache_engine import CACHE


class FastAnalyzer:
    """High-performance binary analysis"""

    def __init__(self, scanner=None, disassembler=None, num_threads=None):
        self.scanner = scanner
        self.disasm = disassembler
        self.num_threads = num_threads or 8
        self.pool = ThreadPoolExecutor(max_workers=self.num_threads)

    # ============================================
    # FAST BYTE SEARCH — SIMD-like
    # ============================================
    def fast_search_bytes(self, data, needle):
        """Search bytes — uses bytes.find (C-native, fast)"""
        results = []
        start = 0
        while True:
            idx = data.find(needle, start)
            if idx < 0:
                break
            results.append(idx)
            start = idx + 1
        return results

    # ============================================
    # FAST AOB SEARCH (with wildcards)
    # ============================================
    def fast_aob_search(self, data, pattern):
        """Search AOB with wildcards — optimized"""
        # Split at wildcard for fast prefix search
        first_wildcard = None
        for i, b in enumerate(pattern):
            if b is None:
                first_wildcard = i
                break

        if first_wildcard is None:
            # No wildcards - use fast bytes.find
            needle = bytes(pattern)
            return self.fast_search_bytes(data, needle)

        # Split into parts
        if first_wildcard > 0:
            prefix = bytes(pattern[:first_wildcard])
            candidates = self.fast_search_bytes(data, prefix)
        else:
            candidates = range(len(data) - len(pattern))

        # Verify each
        results = []
        plen = len(pattern)
        for idx in candidates:
            if idx + plen > len(data):
                break
            match = True
            for j, b in enumerate(pattern):
                if b is not None and data[idx + j] != b:
                    match = False
                    break
            if match:
                results.append(idx)
        return results

    # ============================================
    # PARALLEL REGION SCANNING
    # ============================================
    def scan_regions_parallel(self, func, regions):
        """Scan regions in parallel"""
        results = []
        futures = {self.pool.submit(func, r): r for r in regions}

        for fut in as_completed(futures):
            try:
                r = fut.result(timeout=60)
                if r:
                    results.append(r)
            except Exception:
                pass

        return results

    # ============================================
    # FAST FUNCTION ENUMERATION
    # ============================================
    def fast_find_functions(self, data, base_addr=0):
        """Find function prologues in parallel"""
        # Common x64 prologues
        prologues = [
            b"\x48\x89\x5c\x24\x08",       # mov [rsp+8], rbx
            b"\x48\x89\x6c\x24\x10",       # mov [rsp+10], rbp
            b"\x48\x89\x74\x24\x18",       # mov [rsp+18], rsi
            b"\x48\x89\x7c\x24\x20",       # mov [rsp+20], rdi
            b"\x55\x48\x8b\xec",           # push rbp; mov rbp, rsp
            b"\x40\x53",                   # push rbx
            b"\x40\x55",                   # push rbp
            b"\x40\x56",                   # push rsi
            b"\x40\x57",                   # push rdi
            b"\x48\x83\xec",               # sub rsp, X
        ]

        results = []
        for prologue in prologues:
            for idx in self.fast_search_bytes(data, prologue):
                results.append(base_addr + idx)

        # Deduplicate & sort
        results = sorted(set(results))
        return results

    # ============================================
    # FAST STRING EXTRACTION
    # ============================================
    def fast_extract_strings(self, data, min_len=4):
        """Extract ASCII + UTF-16 strings — fast"""
        import re

        # ASCII
        ascii_pattern = rb"[\x20-\x7E]{%d,256}" % min_len
        ascii_results = [
            {"offset": m.start(), "str": m.group().decode("ascii", "ignore"), "type": "ascii"}
            for m in re.finditer(ascii_pattern, data)
        ]

        # UTF-16
        utf16_pattern = rb"(?:[\x20-\x7E]\x00){%d,128}" % min_len
        utf16_results = []
        for m in re.finditer(utf16_pattern, data):
            try:
                s = m.group().decode("utf-16-le")
                utf16_results.append({"offset": m.start(), "str": s, "type": "utf16"})
            except Exception:
                pass

        return ascii_results + utf16_results

    # ============================================
    # FAST ENTROPY
    # ============================================
    def fast_entropy(self, data):
        """Fast entropy calculation using numpy if available"""
        try:
            import numpy as np
            arr = np.frombuffer(data, dtype=np.uint8)
            counts = np.bincount(arr, minlength=256)
            probs = counts / len(arr)
            probs = probs[probs > 0]
            return -np.sum(probs * np.log2(probs))
        except ImportError:
            import math
            from collections import Counter
            if not data:
                return 0
            c = Counter(data)
            n = len(data)
            return -sum((v/n) * math.log2(v/n) for v in c.values())


# Global
FAST = None
