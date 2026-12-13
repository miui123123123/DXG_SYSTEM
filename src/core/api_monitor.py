"""
API Monitor - Complete API call logging (IDA/API Monitor style)
"""
from collections import defaultdict
import time


class APIMonitor:
    """Logs and analyzes API calls"""

    def __init__(self):
        self.calls = []
        self.counts = defaultdict(int)
        self.filters = set()
        self.whitelist = set()
        self.blacklist = set()
        self.start_time = time.time()

    def log_call(self, dll, function, args=None, retval=None, thread=0):
        """Log an API call"""
        # Apply filters
        if self.whitelist and f"{dll}!{function}" not in self.whitelist:
            return
        if f"{dll}!{function}" in self.blacklist:
            return

        entry = {
            "ts": time.time() - self.start_time,
            "dll": dll,
            "function": function,
            "args": args or [],
            "retval": retval,
            "thread": thread,
        }
        self.calls.append(entry)
        self.counts[f"{dll}!{function}"] += 1

    def whitelist_api(self, api):
        self.whitelist.add(api)

    def blacklist_api(self, api):
        self.blacklist.add(api)

    def top_apis(self, n=20):
        return sorted(self.counts.items(), key=lambda x: -x[1])[:n]

    def calls_for(self, function):
        return [c for c in self.calls if c["function"] == function]

    def categories(self):
        """Group APIs by category"""
        categories = {
            "File I/O": ["CreateFile", "ReadFile", "WriteFile", "DeleteFile", "FindFirstFile"],
            "Memory": ["VirtualAlloc", "VirtualFree", "HeapAlloc", "malloc", "free"],
            "Process": ["CreateProcess", "OpenProcess", "TerminateProcess", "CreateThread"],
            "Registry": ["RegOpenKey", "RegQueryValue", "RegSetValue", "RegCloseKey"],
            "Network": ["send", "recv", "connect", "socket", "WSAStartup"],
            "Crypto": ["CryptEncrypt", "CryptDecrypt", "BCryptEncrypt", "BCryptDecrypt"],
            "UI": ["CreateWindow", "ShowWindow", "MessageBox", "GetMessage"],
            "Input": ["GetAsyncKeyState", "GetKeyState", "ReadConsoleInput"],
        }
        result = defaultdict(int)
        for api, count in self.counts.items():
            fname = api.split("!")[-1]
            for cat, patterns in categories.items():
                if any(p in fname for p in patterns):
                    result[cat] += count
                    break
        return dict(result)

    def report(self):
        return {
            "total_calls": len(self.calls),
            "unique_apis": len(self.counts),
            "duration": time.time() - self.start_time,
            "top_apis": self.top_apis(20),
            "categories": self.categories(),
        }

    def export(self, path):
        import json
        from pathlib import Path
        Path(path).write_text(json.dumps({
            "calls": self.calls[-10000:],  # last 10k
            "counts": dict(self.counts),
            "report": self.report(),
        }, indent=2, default=str), encoding="utf-8")
        return path
