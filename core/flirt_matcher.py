"""
FLIRT Matcher - Fast Library Identification and Recognition Technology
Matches known library functions to auto-rename them
"""
import struct
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class FLIRTMatcher:
    """FLIRT-style signature matcher"""

    def __init__(self):
        self.sigs_dir = DXG_ROOT / "signatures"
        self.sigs_dir.mkdir(parents=True, exist_ok=True)
        self.signatures = []

    def parse_pat(self, pat_content):
        """
        Parse FLIRT .pat format:
        PATTERN LEN CRC SIZE :OFFSET NAME
        Example: 488B05.... 20 1234 0042 :0000 printf
        """
        sigs = []
        for line in pat_content.splitlines():
            line = line.strip()
            if not line or line.startswith(";"):
                continue
            parts = line.split()
            if len(parts) < 5:
                continue
            pattern_hex = parts[0]
            try:
                crc_len = int(parts[1], 16)
                crc = int(parts[2], 16)
                func_size = int(parts[3], 16)
                name = parts[5] if len(parts) > 5 else f"sub_{len(sigs)}"
            except (ValueError, IndexError):
                continue

            # Parse pattern with wildcards
            pattern_bytes = []
            mask_bytes = []
            for i in range(0, len(pattern_hex), 2):
                cell = pattern_hex[i:i+2]
                if cell == ".." or cell == "??":
                    pattern_bytes.append(0x00)
                    mask_bytes.append(0x00)
                else:
                    try:
                        pattern_bytes.append(int(cell, 16))
                        mask_bytes.append(0xFF)
                    except ValueError:
                        pattern_bytes.append(0x00)
                        mask_bytes.append(0x00)

            sigs.append({
                "pattern": bytes(pattern_bytes),
                "mask": bytes(mask_bytes),
                "crc_len": crc_len,
                "crc": crc,
                "size": func_size,
                "name": name,
            })
        return sigs

    def load_sig_file(self, path):
        """Load a .pat file"""
        path = Path(path)
        if not path.exists():
            return []
        content = path.read_text(encoding="utf-8", errors="ignore")
        sigs = self.parse_pat(content)
        self.signatures.extend(sigs)
        return sigs

    def load_all(self):
        """Load all .pat files in signatures/"""
        total = 0
        for pat in self.sigs_dir.glob("**/*.pat"):
            sigs = self.load_sig_file(pat)
            total += len(sigs)
        return total

    def match_at(self, data, offset):
        """Try to match signatures at given offset"""
        matches = []
        for sig in self.signatures:
            plen = len(sig["pattern"])
            if offset + plen > len(data):
                continue
            # Apply mask
            ok = True
            for i in range(plen):
                if sig["mask"][i] == 0xFF:
                    if data[offset + i] != sig["pattern"][i]:
                        ok = False
                        break
            if ok:
                matches.append(sig)
        return matches

    def scan_region(self, scanner, region, max_matches=100):
        """Scan a memory region for FLIRT matches"""
        data = scanner.read(region["start"], min(region["size"], 16*1024*1024))
        results = []
        for i in range(len(data) - 32):
            matches = self.match_at(data, i)
            for m in matches[:3]:
                results.append({
                    "addr": hex(region["start"] + i),
                    "name": m["name"],
                    "size": m["size"],
                    "region": region["path"],
                })
                if len(results) >= max_matches:
                    return results
        return results

    def build_custom_signature(self, name, func_bytes, func_size):
        """Build a custom signature from function bytes"""
        pattern = func_bytes[:32]
        mask = b"\xFF" * len(pattern)
        self.signatures.append({
            "pattern": pattern,
            "mask": mask,
            "crc_len": 0,
            "crc": 0,
            "size": func_size,
            "name": name,
        })
        return len(self.signatures) - 1

    def export_signatures(self, path):
        """Export all signatures to .pat format"""
        lines = ["; DXG FLIRT Signatures", "; Generated automatically", ""]
        for sig in self.signatures:
            pattern_hex = ""
            for b, m in zip(sig["pattern"], sig["mask"]):
                if m == 0:
                    pattern_hex += ".."
                else:
                    pattern_hex += f"{b:02X}"
            lines.append(
                f"{pattern_hex} {sig['crc_len']:02X} {sig['crc']:04X} "
                f"{sig['size']:04X} :0000 {sig['name']}"
            )
        Path(path).write_text("\n".join(lines), encoding="utf-8")
        return path
