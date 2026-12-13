"""
Semantic Tagger - Assigns semantic labels to functions
Each function gets: role, tags, confidence
"""
import re


class SemanticTagger:
    """Tags functions with semantic information"""

    # Tag categories
    TAGS = {
        # Functional roles
        "io": ["file", "read", "write", "open", "close", "create", "delete"],
        "network": ["send", "recv", "socket", "connect", "http", "tcp", "udp"],
        "crypto": ["encrypt", "decrypt", "hash", "sign", "verify", "random"],
        "graphics": ["draw", "render", "pixel", "shader", "texture", "sprite"],
        "audio": ["play", "sound", "audio", "music", "sample"],
        "input": ["key", "mouse", "click", "touch", "button"],
        "memory": ["alloc", "free", "malloc", "new", "delete", "resize"],
        "string": ["strlen", "strcpy", "strcat", "strcmp", "format"],
        "math": ["sqrt", "sin", "cos", "pow", "log", "random"],
        "state": ["save", "load", "state", "config", "settings"],
        "ui": ["window", "dialog", "message", "menu", "button", "label"],
        "debug": ["log", "trace", "error", "warning", "assert"],
        "thread": ["thread", "mutex", "lock", "atomic", "sync"],
        "time": ["time", "tick", "clock", "delay", "sleep"],

        # Behavior tags
        "hot": [],  # set dynamically
        "cold": [],
        "large": [],  # big function
        "small": [],
        "complex": [],
        "simple": [],

        # Quality tags
        "entry_point": [],
        "wrapper": [],
        "recursive": [],
        "leaf": [],
    }

    def __init__(self, quantum_state=None):
        self.state = quantum_state
        self.tagged = {}

    def tag_function(self, name, addr="", size=0, body_hex="", call_count=0):
        """Tag a function"""
        tags = set()
        lower_name = name.lower()

        # From name
        for tag, keywords in self.TAGS.items():
            for kw in keywords:
                if kw in lower_name:
                    tags.add(tag)

        # From size
        if size > 0:
            if size > 4096:
                tags.add("large")
            elif size < 64:
                tags.add("small")

        # From call count
        if call_count > 500:
            tags.add("hot")
        elif call_count < 5:
            tags.add("cold")

        # From body
        if body_hex:
            try:
                body = bytes.fromhex(body_hex[:2000])
                # Check if recursive (contains its own address)
                if addr:
                    addr_bytes_le = (addr & 0xFFFFFFFF).to_bytes(4, "little")
                    if addr_bytes_le in body:
                        tags.add("recursive")

                # Check for wrapper pattern
                if b"\xff\x25" in body or body.endswith(b"\xe9"):
                    tags.add("wrapper")
            except Exception:
                pass

        # Detect entry_point by name
        if "main" in lower_name or "WinMain" in name or "DllMain" in name:
            tags.add("entry_point")

        self.tagged[name] = {
            "name": name,
            "addr": addr,
            "size": size,
            "tags": sorted(tags),
            "call_count": call_count,
        }
        return sorted(tags)

    def tag_all(self, functions, call_counts=None):
        """Tag a list of functions"""
        call_counts = call_counts or {}
        for f in functions:
            name = f.get("name", "?")
            self.tag_function(
                name,
                addr=f.get("addr", ""),
                size=f.get("size", 0),
                body_hex=f.get("body_hex", ""),
                call_count=call_counts.get(name, 0),
            )
        return self.tagged

    def filter_by_tag(self, tag):
        return [v for v in self.tagged.values() if tag in v["tags"]]

    def report(self):
        tag_counts = {}
        for v in self.tagged.values():
            for tag in v["tags"]:
                tag_counts[tag] = tag_counts.get(tag, 0) + 1
        return {
            "total_tagged": len(self.tagged),
            "tag_distribution": dict(sorted(tag_counts.items(), key=lambda x: -x[1])),
            "functions": list(self.tagged.values())[:100],
        }
