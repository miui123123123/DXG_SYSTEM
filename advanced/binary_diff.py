"""
Binary Diff - Compare two binary versions (patch analysis)
"""
import hashlib
import struct
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class BinaryDiff:
    """Compare two binaries and find differences"""

    def __init__(self):
        self.diff = []

    def compare_files(self, file_a, file_b):
        """Compare two files"""
        a = Path(file_a).read_bytes()
        b = Path(file_b).read_bytes()

        result = {
            "file_a": str(file_a),
            "file_b": str(file_b),
            "size_a": len(a),
            "size_b": len(b),
            "sha256_a": hashlib.sha256(a).hexdigest(),
            "sha256_b": hashlib.sha256(b).hexdigest(),
            "size_diff": len(b) - len(a),
            "identical": a == b,
            "blocks_changed": 0,
            "block_details": [],
        }

        if result["identical"]:
            return result

        # Compare in 4KB blocks
        BLOCK = 4096
        max_len = max(len(a), len(b))

        for offset in range(0, max_len, BLOCK):
            block_a = a[offset:offset+BLOCK]
            block_b = b[offset:offset+BLOCK]
            if block_a != block_b:
                result["blocks_changed"] += 1
                if len(result["block_details"]) < 100:
                    result["block_details"].append({
                        "offset": hex(offset),
                        "size_a": len(block_a),
                        "size_b": len(block_b),
                        "hash_a": hashlib.md5(block_a).hexdigest()[:8],
                        "hash_b": hashlib.md5(block_b).hexdigest()[:8],
                    })

        return result

    def compare_byte_by_byte(self, file_a, file_b, max_diffs=1000):
        """Detailed byte-by-byte comparison"""
        a = Path(file_a).read_bytes()
        b = Path(file_b).read_bytes()

        diffs = []
        min_len = min(len(a), len(b))

        for i in range(min_len):
            if a[i] != b[i]:
                diffs.append({
                    "offset": hex(i),
                    "byte_a": f"{a[i]:02x}",
                    "byte_b": f"{b[i]:02x}",
                })
                if len(diffs) >= max_diffs:
                    break

        return {
            "total_diffs": len(diffs),
            "diffs": diffs,
        }

    def build_patch(self, file_a, file_b, patch_path):
        """Create a patch file (differential)"""
        a = Path(file_a).read_bytes()
        b = Path(file_b).read_bytes()

        patch = []
        BLOCK = 4096

        for offset in range(0, max(len(a), len(b)), BLOCK):
            block_a = a[offset:offset+BLOCK]
            block_b = b[offset:offset+BLOCK]
            if block_a != block_b:
                patch.append({
                    "offset": offset,
                    "new": block_b.hex(),
                })

        # Write patch
        import json
        Path(patch_path).write_text(
            json.dumps({
                "source": str(file_a),
                "target": str(file_b),
                "size_a": len(a),
                "size_b": len(b),
                "blocks": patch,
            }, indent=2),
            encoding="utf-8"
        )
        return {"patch": str(patch_path), "blocks": len(patch)}

    def apply_patch(self, source_file, patch_file, output_file):
        """Apply a patch"""
        import json
        source = bytearray(Path(source_file).read_bytes())
        patch = json.loads(Path(patch_file).read_text())

        for block in patch["blocks"]:
            offset = block["offset"]
            new_data = bytes.fromhex(block["new"])
            if offset + len(new_data) > len(source):
                source.extend(b"\x00" * (offset + len(new_data) - len(source)))
            source[offset:offset+len(new_data)] = new_data

        Path(output_file).write_bytes(bytes(source))
        return {"output": str(output_file)}

    def save_report(self, result, name="binary_diff.json"):
        import json
        out = DXG_ROOT / "reports" / name
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(result, indent=2, default=str), encoding="utf-8")
        return out
