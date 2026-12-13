"""Diff Engine - Compare memory snapshots"""
import hashlib
import json


class DiffEngine:
    def __init__(self):
        self.snapshots = {}

    def take_snapshot(self, scanner, region, label=""):
        data = scanner.read(region["start"], min(region["size"], 4*1024*1024))
        h = hashlib.sha256(data).hexdigest()
        self.snapshots[label or hex(region["start"])] = {
            "addr": region["start"],
            "size": len(data),
            "hash": h,
            "data": data.hex()[:2000],
        }
        return h

    def diff(self, label_a, label_b):
        a = self.snapshots.get(label_a)
        b = self.snapshots.get(label_b)
        if not a or not b:
            return {"error": "snapshot missing"}
        changes = []
        da, db = bytes.fromhex(a["data"]), bytes.fromhex(b["data"])
        minlen = min(len(da), len(db))
        for i in range(minlen):
            if da[i] != db[i]:
                changes.append({"off": i, "old": da[i], "new": db[i]})
        return {
            "old_hash": a["hash"],
            "new_hash": b["hash"],
            "changes_count": len(changes),
            "changes": changes[:500],
        }
