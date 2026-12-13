"""
Magic Strings - Extract REAL function/class names from debug strings
مستوحى من IDA Magic Strings (Joxean Koret)

بدل تخمين الأسماء، يستخرجها من:
1. Source file paths (foo.cpp, bar.h)
2. Function name candidates in strings
3. Class names from RTTI
4. NLTK-filtered meaningful tokens

ثم يربطها بالـ functions عبر XRefs.
"""
import re
import os
from collections import Counter, defaultdict


class MagicStrings:
    """Extract real names from strings + XRefs"""

    # ============================================
    # Patterns
    # ============================================
    SOURCE_FILES_REGEXP = r"([a-z_\/\\][a-z0-9_/\\:\-\.@]+\.(c|cc|cxx|c\+\+|cpp|h|hpp|m|rs|go|ml))($|:| )"

    FUNCTION_NAMES_REGEXP = r"([A-Za-z_][A-Za-z0-9_]{2,}((::)+[A-Za-z_][A-Za-z0-9_]*)*)"

    CLASS_NAMES_REGEXP = r"([A-Za-z_][A-Za-z0-9_]*(::(<[a-z0-9_]+>|~{0,1}[A-Za-z0-9_]+))+)\({0,1}"

    LANGS = {
        "C/C++": ["c", "cc", "cxx", "cpp", "h", "hpp"],
        "C": ["c"],
        "C++": ["cc", "cxx", "cpp", "hpp", "c++"],
        "Obj-C": ["m"],
        "Rust": ["rs"],
        "Golang": ["go"],
        "OCaml": ["ml"],
    }

    NOT_FUNCTION_NAMES = {
        "copyright", "char", "bool", "int", "unsigned", "long", "double",
        "float", "signed", "license", "version", "cannot", "error", "invalid",
        "null", "warning", "general", "argument", "written", "report", "failed",
        "assert", "object", "integer", "unknown", "localhost", "native",
        "memory", "system", "write", "read", "open", "close", "help", "exit",
        "test", "return", "libs", "home", "ambiguous", "internal", "request",
        "inserting", "deleting", "removing", "updating", "adding", "assertion",
        "flags", "overflow", "enabled", "disabled", "enable", "disable",
        "virtual", "client", "server", "switch", "while", "offset", "abort",
        "panic", "static", "updated", "pointer", "reason", "month", "year",
        "week", "hour", "minute", "second", "monday", "tuesday", "wednesday",
        "thursday", "friday", "saturday", "sunday", "january", "february",
        "march", "april", "may", "june", "july", "august", "september",
        "october", "november", "december", "arguments", "corrupt", "corrupted",
        "default", "success", "expecting", "missing", "phrase", "unrecognized",
        "undefined", "true", "false", "yes", "no", "on", "off", "start", "end",
        "left", "right", "up", "down", "the", "and", "for", "with", "from",
        "into", "that", "this", "has", "have", "been", "was", "will", "would",
        "could", "should", "which", "there", "these", "those", "than", "then",
    }

    def __init__(self):
        self.source_files = {}
        self.function_candidates = {}   # func_addr → {candidate: {refs}}
        self.class_objects = []
        self.rarity = {}

    # ============================================
    # EXTRACTION
    # ============================================
    def scan_strings(self, scanner, regions=None, min_len=4):
        """
        Scan memory for strings, find source file names, function names, classes
        """
        if regions is None:
            regions = scanner.list_regions(max_size=16*1024*1024)[:30]

        strings = []

        for region in regions:
            data = scanner.read(region["start"], min(region["size"], 4*1024*1024))
            if not data or len(data) < 16:
                continue

            base = region["start"]

            # ASCII strings
            for m in re.finditer(rb"[\x20-\x7E]{%d,512}" % min_len, data):
                s = m.group().decode("ascii", "ignore")
                addr = base + m.start()
                strings.append({"addr": addr, "str": s, "encoding": "ascii"})

            # UTF-16 strings
            for m in re.finditer(rb"(?:[\x20-\x7E]\x00){%d,256}" % min_len, data):
                try:
                    s = m.group().decode("utf-16-le")
                    addr = base + m.start()
                    strings.append({"addr": addr, "str": s, "encoding": "utf-16"})
                except Exception:
                    pass

        return strings

    def find_source_files(self, strings):
        """Find source file paths in strings"""
        total = 0
        for s in strings:
            text = s["str"]
            if len(text) < 6:
                continue

            for m in re.finditer(self.SOURCE_FILES_REGEXP, text, re.IGNORECASE):
                full_path = m.group(1)
                if full_path not in self.source_files:
                    self.source_files[full_path] = []
                self.source_files[full_path].append({
                    "addr": s["addr"],
                    "string": text[:200],
                })
                total += 1
                break  # one per string

        return total

    def find_function_candidates(self, strings, function_addrs=None):
        """
        Find function name candidates.
        function_addrs: set of known function addresses to link refs
        """
        for s in strings:
            text = s["str"]
            if len(text) < 4:
                continue

            # Skip obvious non-code strings
            if text[0] in (" ", "\t") or text.startswith("http"):
                continue

            # Try to match function names
            for m in re.finditer(self.FUNCTION_NAMES_REGEXP, text):
                candidate = m.group(1)

                # Skip if too short or common word
                if not self._is_valid_candidate(candidate):
                    continue

                # Skip if contains spaces or weird chars
                if " " in candidate or len(candidate) > 80:
                    continue

                # Skip snake_case with very short parts
                parts = re.split(r"[_::]", candidate)
                if all(len(p) <= 2 for p in parts):
                    continue

                # Add as a candidate (linked to string address)
                self.rarity.setdefault(candidate, set()).add(s["addr"])

        return len(self.rarity)

    def _is_valid_candidate(self, candidate):
        """Filter valid function name candidates"""
        if len(candidate) < 4:
            return False

        lower = candidate.lower()
        if lower in self.NOT_FUNCTION_NAMES:
            return False

        # Skip if starts with lowercase common word
        first_part = candidate.split("_")[0].split("::")[0].lower()
        if first_part in self.NOT_FUNCTION_NAMES:
            return False

        # Skip if all lowercase common English
        if candidate.islower() and "_" not in candidate and "::" not in candidate:
            if len(candidate) < 8:
                return False
            # Skip very common words
            common = {"string", "message", "return", "result", "number", "buffer",
                      "pointer", "result", "default", "command", "process",
                      "version", "release", "debug", "trace", "value", "input"}
            if lower in common:
                return False

        return True

    def find_class_names(self, strings, symbols=None):
        """Find class names from strings + symbols"""
        classes = []

        # From RTTI symbols
        if symbols:
            for sym in symbols:
                name = sym.get("name", "")
                if "::" in name:
                    classes.append({
                        "addr": sym.get("addr"),
                        "name": name,
                        "source": "symbol",
                    })

        # From strings
        for s in strings:
            text = s["str"]
            for m in re.finditer(self.CLASS_NAMES_REGEXP, text):
                candidate = m.group(1)
                if "::" in candidate and len(candidate) < 200:
                    classes.append({
                        "addr": s["addr"],
                        "name": candidate,
                        "source": "string",
                    })

        return classes

    # ============================================
    # CORRELATION - Link names to functions
    # ============================================
    def link_to_functions(self, xrefs, function_addrs):
        """
        Link candidate names to functions using XRefs.
        xrefs: {string_addr: [code_addr, ...]}
        function_addrs: {code_addr: function_start_addr}
        """
        linked = defaultdict(set)  # func_start → {candidate, ...}
        raw_strings = defaultdict(set)  # func_start → {string, ...}

        for candidate, str_addrs in self.rarity.items():
            for str_addr in str_addrs:
                # Which functions reference this string?
                ref_funcs = set()
                for ref in xrefs.get(str_addr, []):
                    func_start = function_addrs.get(ref)
                    if func_start is not None:
                        ref_funcs.add(func_start)

                for func_start in ref_funcs:
                    linked[func_start].add(candidate)
                    raw_strings[func_start].add(candidate)

        return dict(linked), dict(raw_strings)

    # ============================================
    # RESOLUTION - Pick best name for each function
    # ============================================
    def resolve_names(self, linked, original_names=None):
        """
        For each function, pick the best candidate name.
        Prefers rare (unique) candidates.
        """
        original_names = original_names or {}
        resolved = {}

        for func_addr, candidates in linked.items():
            # Prefer candidates that only appear once (high signal)
            unique = [c for c in candidates if len(self.rarity.get(c, set())) == 1]

            if len(unique) == 1:
                resolved[func_addr] = {
                    "new_name": unique[0],
                    "confidence": 1.0,
                    "reason": "unique_candidate",
                    "candidates": list(candidates),
                }
            elif unique:
                # Multiple unique; pick the longest (most descriptive)
                best = max(unique, key=len)
                resolved[func_addr] = {
                    "new_name": best,
                    "confidence": 0.85,
                    "reason": "best_of_multiple",
                    "candidates": list(candidates),
                }
            else:
                # All candidates appear multiple times; pick most common
                from collections import Counter
                counts = Counter()
                for c in candidates:
                    counts[c] = len(self.rarity.get(c, set()))
                best = min(counts.items(), key=lambda x: x[1])
                resolved[func_addr] = {
                    "new_name": best[0],
                    "confidence": 0.6,
                    "reason": "least_common",
                    "candidates": list(candidates),
                }

        return resolved

    # ============================================
    # SOURCE FILE BASED RENAMING
    # ============================================
    def name_by_source_file(self, xrefs, function_addrs, basename_only=True):
        """Rename functions based on the source file they came from"""
        result = {}

        for src_path, refs in self.source_files.items():
            base = os.path.basename(src_path)
            stem = os.path.splitext(base)[0] if basename_only else src_path

            for r in refs:
                string_addr = r["addr"]
                for ref in xrefs.get(string_addr, []):
                    func_start = function_addrs.get(ref)
                    if func_start is not None:
                        name = f"{stem}_{func_start:08x}"
                        if func_start not in result:
                            result[func_start] = {
                                "new_name": name,
                                "source_file": src_path,
                                "confidence": 0.9,
                            }

        return result

    # ============================================
    # REPORT
    # ============================================
    def report(self):
        return {
            "source_files_found": len(self.source_files),
            "function_candidates": len(self.rarity),
            "class_objects": len(self.class_objects),
            "source_files": list(self.source_files.keys())[:50],
            "top_candidates": sorted(
                self.rarity.keys(),
                key=lambda c: len(self.rarity[c])
            )[:30],
        }
