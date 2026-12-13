"""
Behavior Tracer - يتابع ما تفعله كل دالة أثناء عمل اللعبة

الفرق عن decompiler عادي:
- Decompiler: يعرض assembly (static)
- Behavior Tracer: يعرض ما فعلته فعلياً (dynamic)

مثال:
  Decompiler: FUN_401000(arg1, arg2)
  Behavior: FUN_401000() → استُدعيت 234 مرة
           → قرأت 12 string
           → كتبت 8 with values
           → نادت VirtualAlloc(0x1000)
           → أرجع 1,234,567
"""
import time
from collections import defaultdict, deque


class BehaviorTracer:
    """Traces what functions DO, not just what they are"""

    def __init__(self):
        # For each function, track what it does
        self.functions = defaultdict(lambda: {
            "name": None,
            "addr": None,
            "call_count": 0,
            "first_call": 0,
            "last_call": 0,
            "callers": set(),
            "callees": set(),
            "args_seen": deque(maxlen=100),
            "returns_seen": deque(maxlen=100),
            "strings_read": set(),
            "strings_written": set(),
            "memory_reads": defaultdict(int),
            "memory_writes": defaultdict(int),
            "apis_called": defaultdict(int),
            "exceptions": 0,
            "mean_duration_ms": 0,
        })

        # Time tracking
        self._call_starts = {}
        self._durations = defaultdict(list)

    # ============================================
    # RECORDING
    # ============================================
    def record_call(self, func_name, addr, args=None, caller=None):
        """Record a function call"""
        key = f"{func_name}@{hex(addr) if isinstance(addr, int) else addr}"
        f = self.functions[key]
        f["name"] = func_name
        f["addr"] = addr
        f["call_count"] += 1
        now = time.time()
        if f["first_call"] == 0:
            f["first_call"] = now
        f["last_call"] = now

        if caller:
            f["callers"].add(caller)

        if args:
            f["args_seen"].append({
                "ts": now,
                "args": list(args)[:8],
            })

        self._call_starts[key] = now
        return key

    def record_return(self, func_name, addr, retval=None):
        """Record a function return"""
        key = f"{func_name}@{hex(addr) if isinstance(addr, int) else addr}"
        start = self._call_starts.pop(key, None)
        if start:
            self._durations[key].append(time.time() - start)

        if retval is not None:
            self.functions[key]["returns_seen"].append({
                "ts": time.time(),
                "ret": str(retval)[:64],
            })

    def record_string_read(self, func_name, addr, value):
        """Record a string read by a function"""
        key = f"{func_name}@{hex(addr) if isinstance(addr, int) else addr}"
        self.functions[key]["strings_read"].add(value[:128])

    def record_string_write(self, func_name, addr, value):
        """Record a string written"""
        key = f"{func_name}@{hex(addr) if isinstance(addr, int) else addr}"
        self.functions[key]["strings_written"].add(value[:128])

    def record_memory(self, func_name, addr, target_addr, size, is_write=False):
        """Record memory access"""
        key = f"{func_name}@{hex(addr) if isinstance(addr, int) else addr}"
        if is_write:
            self.functions[key]["memory_writes"][hex(target_addr)] += 1
        else:
            self.functions[key]["memory_reads"][hex(target_addr)] += 1

    def record_api_call(self, func_name, addr, api_name):
        """Record an API call"""
        key = f"{func_name}@{hex(addr) if isinstance(addr, int) else addr}"
        self.functions[key]["apis_called"][api_name] += 1

    # ============================================
    # ANALYSIS
    # ============================================
    def classify(self, key):
        """Classify what a function does"""
        f = self.functions[key]
        hints = []

        # File I/O
        if any("file" in s.lower() or ".txt" in s.lower() or ".cfg" in s.lower()
               for s in f["strings_read"]):
            hints.append("reads_files")

        # Network
        apis = set(f["apis_called"].keys())
        if any("WSA" in a or "send" in a or "recv" in a for a in apis):
            hints.append("network")

        # Memory
        if any("alloc" in a.lower() for a in apis):
            hints.append("allocator")

        if any("memcpy" in a or "memset" in a for a in apis):
            hints.append("memory_op")

        # Crypto
        if any("crypt" in a.lower() for a in apis):
            hints.append("crypto")

        # Input
        if any("getasynckeystate" in a.lower() for a in apis):
            hints.append("input_handler")

        # Rendering
        if any("d3d" in a.lower() or "gdi" in a.lower() for a in apis):
            hints.append("graphics")

        # String ops
        if f["strings_read"] and not f["strings_written"]:
            hints.append("string_reader")

        if f["strings_written"]:
            hints.append("string_writer")

        # Persistent
        if f["call_count"] > 100:
            hints.append("hot_path")

        if f["call_count"] < 3:
            hints.append("cold_path")

        # Timing
        durations = self._durations.get(key, [])
        if durations:
            avg = sum(durations) / len(durations) * 1000
            f["mean_duration_ms"] = avg
            if avg > 50:
                hints.append("slow")
            elif avg < 0.5:
                hints.append("fast")

        return hints

    def get_meaning(self, key):
        """Extract semantic meaning of a function"""
        f = self.functions[key]
        hints = self.classify(key)

        # Compose descriptive name
        parts = []

        if "network" in hints:
            parts.append("Network")
        if "crypto" in hints:
            parts.append("Crypto")
        if "allocator" in hints:
            parts.append("Allocator")
        if "input_handler" in hints:
            parts.append("InputHandler")
        if "graphics" in hints:
            parts.append("Render")
        if "reads_files" in hints:
            parts.append("FileReader")

        action = ""
        if f["strings_written"]:
            action = "Writer"
        elif f["strings_read"]:
            action = "Reader"

        if not parts:
            parts.append("Processor")

        meaning = "".join(parts) + action or "Function"

        return {
            "key": key,
            "suggested_name": meaning,
            "hints": hints,
            "call_count": f["call_count"],
            "callers_count": len(f["callers"]),
            "callees_count": len(f["callees"]),
            "strings_read": len(f["strings_read"]),
            "strings_written": len(f["strings_written"]),
            "apis_called": dict(f["apis_called"]),
        }

    def top_hot_functions(self, n=20):
        """Most called functions"""
        funcs = [(k, self.functions[k]["call_count"]) for k in self.functions]
        funcs.sort(key=lambda x: -x[1])
        return funcs[:n]

    def report(self):
        total_calls = sum(f["call_count"] for f in self.functions.values())

        return {
            "total_functions_traced": len(self.functions),
            "total_calls": total_calls,
            "functions": [
                {
                    "key": k,
                    **self.get_meaning(k),
                }
                for k in list(self.functions.keys())[:500]
            ],
        }
