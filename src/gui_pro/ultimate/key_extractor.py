"""
Key Extractor + Save Editor + Memory Streamer v2
Features:
- AES/DES/RSA key detection
- Base64 keys
- Hex keys
- Save game editor
- Memory live streaming
- Snapshot & restore
"""
import re
import time
import threading
import struct
from pathlib import Path
from collections import Counter


class KeyExtractor:
    """Find cryptographic keys"""

    def __init__(self, scanner=None):
        self.scanner = scanner
        self.results = {}

    def find_aes_keys(self, max_results=30):
        results = []
        if not self.scanner:
            return results

        regions = self.scanner.list_regions(max_size=32 * 1024 * 1024)[:20]

        for r in regions:
            try:
                data = self.scanner.read(r["start"], min(r["size"], 4 * 1024 * 1024))
                if not data:
                    continue
                for size in (16, 24, 32):
                    for i in range(0, len(data) - size, size):
                        chunk = data[i:i+size]
                        ent = self._entropy(chunk)
                        if ent > 7.5:
                            results.append({
                                "addr": hex(r["start"] + i),
                                "size": size,
                                "key_hex": chunk.hex(),
                                "entropy": round(ent, 2),
                                "type": f"aes{size*8}",
                            })
                            if len(results) >= max_results:
                                return results
            except Exception:
                pass
        return results

    def find_base64_strings(self, min_len=20):
        results = []
        if not self.scanner:
            return results
        for r in self.scanner.list_regions(max_size=16*1024*1024)[:10]:
            try:
                data = self.scanner.read(r["start"], min(r["size"], 1024*1024))
                pattern = rb"[A-Za-z0-9+/]{%d,}={0,2}" % min_len
                for m in re.finditer(pattern, data):
                    results.append({
                        "addr": hex(r["start"] + m.start()),
                        "length": len(m.group()),
                        "data": m.group().decode("ascii", "ignore"),
                    })
                    if len(results) >= 50:
                        return results
            except Exception:
                pass
        return results

    def find_hex_keys(self, min_len=32):
        results = []
        if not self.scanner:
            return results
        for r in self.scanner.list_regions(max_size=16*1024*1024)[:10]:
            try:
                data = self.scanner.read(r["start"], min(r["size"], 1024*1024))
                pattern = rb"[0-9a-fA-F]{%d,}" % min_len
                for m in re.finditer(pattern, data):
                    results.append({
                        "addr": hex(r["start"] + m.start()),
                        "length": len(m.group()),
                        "data": m.group().decode("ascii", "ignore"),
                    })
                    if len(results) >= 30:
                        return results
            except Exception:
                pass
        return results

    def find_rsa_keys(self):
        """Find PEM-encoded RSA keys"""
        results = []
        if not self.scanner:
            return results
        for r in self.scanner.list_regions(max_size=16*1024*1024)[:10]:
            try:
                data = self.scanner.read(r["start"], min(r["size"], 1024*1024))
                for m in re.finditer(rb"-----BEGIN[^-]+-----", data):
                    results.append({
                        "addr": hex(r["start"] + m.start()),
                        "type": m.group().decode("ascii", "ignore"),
                    })
            except Exception:
                pass
        return results

    def _entropy(self, data):
        import math
        if not data:
            return 0
        c = Counter(data)
        n = len(data)
        return -sum((v/n) * math.log2(v/n) for v in c.values())

    def report(self):
        return {
            "aes_keys": self.find_aes_keys(20),
            "base64": self.find_base64_strings(15),
            "hex": self.find_hex_keys(15),
            "rsa": self.find_rsa_keys(),
        }


class SaveGameEditor:
    """Edit save game files"""

    def __init__(self):
        self.save_data = None
        self.save_path = None
        self.history = []

    def load(self, path):
        try:
            self.save_path = Path(path)
            self.save_data = self.save_path.read_bytes()
            return {"success": True, "size": len(self.save_data)}
        except Exception as e:
            return {"error": str(e)}

    def save(self, path=None):
        if not self.save_data:
            return {"error": "No data"}
        try:
            out = Path(path) if path else self.save_path
            out.write_bytes(self.save_data)
            return {"success": True, "path": str(out)}
        except Exception as e:
            return {"error": str(e)}

    def find_ints(self, min_val=0, max_val=999999, limit=500):
        if not self.save_data:
            return []
        results = []
        for i in range(0, len(self.save_data) - 4, 4):
            val = int.from_bytes(self.save_data[i:i+4], "little")
            if min_val <= val <= max_val:
                results.append({"offset": i, "value": val})
                if len(results) >= limit:
                    break
        return results

    def find_floats(self, min_val=0.0, max_val=100000.0, limit=500):
        if not self.save_data:
            return []
        results = []
        for i in range(0, len(self.save_data) - 4, 4):
            val = struct.unpack("<f", self.save_data[i:i+4])[0]
            if min_val <= val <= max_val:
                results.append({"offset": i, "value": round(val, 3)})
                if len(results) >= limit:
                    break
        return results

    def patch_int(self, offset, new_value):
        if not self.save_data:
            return {"error": "No data"}
        try:
            self.history.append(("int", offset, self.save_data[offset:offset+4]))
            buf = bytearray(self.save_data)
            buf[offset:offset+4] = new_value.to_bytes(4, "little")
            self.save_data = bytes(buf)
            return {"success": True}
        except Exception as e:
            return {"error": str(e)}

    def patch_float(self, offset, new_value):
        if not self.save_data:
            return {"error": "No data"}
        try:
            self.history.append(("float", offset, self.save_data[offset:offset+4]))
            buf = bytearray(self.save_data)
            buf[offset:offset+4] = struct.pack("<f", new_value)
            self.save_data = bytes(buf)
            return {"success": True}
        except Exception as e:
            return {"error": str(e)}

    def undo(self):
        if not self.history:
            return {"error": "Nothing to undo"}
        kind, off, old = self.history.pop()
        buf = bytearray(self.save_data)
        buf[off:off+4] = old
        self.save_data = bytes(buf)
        return {"success": True}

    def info(self):
        return {
            "loaded": self.save_data is not None,
            "size": len(self.save_data) if self.save_data else 0,
            "path": str(self.save_path) if self.save_path else None,
            "patches": len(self.history),
        }


class MemoryStreamer:
    """Live memory monitoring"""

    def __init__(self, scanner=None, interval=1.0):
        self.scanner = scanner
        self.interval = interval
        self.running = False
        self.thread = None
        self.watchers = {}
        self.changes = []
        self.lock = threading.Lock()

    def add_watcher(self, addr, size, on_change=None, label=""):
        self.watchers[addr] = {
            "size": size,
            "on_change": on_change,
            "label": label,
            "last": None,
        }

    def remove_watcher(self, addr):
        if addr in self.watchers:
            del self.watchers[addr]

    def start(self):
        if self.running or not self.scanner:
            return
        self.running = True
        self.thread = threading.Thread(target=self._loop, daemon=True)
        self.thread.start()

    def stop(self):
        self.running = False
        if self.thread:
            self.thread.join(timeout=2)

    def _loop(self):
        while self.running:
            with self.lock:
                watchers = list(self.watchers.items())

            for addr, info in watchers:
                try:
                    data = self.scanner.read(addr, info["size"])
                    if data != info["last"]:
                        change = {
                            "ts": round(time.time(), 3),
                            "addr": hex(addr),
                            "label": info["label"],
                            "old": info["last"].hex() if info["last"] else None,
                            "new": data.hex(),
                        }
                        self.changes.append(change)
                        if info["on_change"]:
                            try:
                                info["on_change"](change)
                            except Exception:
                                pass
                        info["last"] = data
                except Exception:
                    pass

            time.sleep(self.interval)

    def get_changes(self, limit=100):
        return self.changes[-limit:]

    def clear(self):
        self.changes.clear()
