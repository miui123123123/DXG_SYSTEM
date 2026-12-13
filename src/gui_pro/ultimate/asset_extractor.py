"""
Asset Extractors v2 — Sprites, Audio, Maps, Fonts, Archives
Features:
- Multi-format detection (PNG, JPG, GIF, BMP, WebP, OGG, MP3, WAV, TTF, ZIP, RAR)
- File extraction with size bounds
- Auto-categorization
- Export to organized folders
- String decryptor (XOR/ROT/Base64)
- Texture atlas reconstruction
"""
import re
import struct
import base64
from pathlib import Path
from collections import Counter


class AssetExtractor:
    """Complete asset extractor"""

    MAGIC = {
        # Images
        b"\x89PNG\r\n\x1a\n": ("png", "images"),
        b"\xff\xd8\xff": ("jpg", "images"),
        b"GIF87a": ("gif", "images"),
        b"GIF89a": ("gif", "images"),
        b"BM": ("bmp", "images"),
        # Audio
        b"OggS": ("ogg", "audio"),
        b"ID3": ("mp3", "audio"),
        b"\xff\xfb": ("mp3", "audio"),
        b"\xff\xf3": ("mp3", "audio"),
        b"\xff\xf2": ("mp3", "audio"),
        b"fLaC": ("flac", "audio"),
        b"RIFF": ("wav", "audio"),
        # Fonts
        b"\x00\x01\x00\x00\x00": ("ttf", "fonts"),
        b"OTTO": ("otf", "fonts"),
        b"wOFF": ("woff", "fonts"),
        b"wOF2": ("woff2", "fonts"),
        # Archives
        b"PK\x03\x04": ("zip", "archives"),
        b"Rar!": ("rar", "archives"),
        b"7z\xbc\xaf\x27\x1c": ("7z", "archives"),
        b"\x1f\x8b": ("gzip", "archives"),
        # Data
        b"<?xml": ("xml", "data"),
        b"{\"": ("json", "data"),
    }

    FILE_ENDS = {
        "png": b"IEND\xaeB`\x82",
        "jpg": b"\xff\xd9",
        "gif": b"\x3b",
        "zip": b"PK\x05\x06",
        "ogg": None,
        "wav": None,
        "mp3": None,
    }

    def __init__(self, scanner=None):
        self.scanner = scanner

    def scan_for_assets(self, max_results=500, min_file_size=64):
        """Scan all regions for assets"""
        assets = []
        if not self.scanner:
            return assets

        regions = self.scanner.list_regions(max_size=32 * 1024 * 1024)[:30]

        for r in regions:
            try:
                data = self.scanner.read(r["start"], min(r["size"], 8 * 1024 * 1024))
                if not data:
                    continue

                for magic, (ext, kind) in self.MAGIC.items():
                    idx = 0
                    while True:
                        idx = data.find(magic, idx)
                        if idx < 0:
                            break
                        assets.append({
                            "addr": r["start"] + idx,
                            "ext": ext,
                            "kind": kind,
                            "magic": magic.hex(),
                            "region": r["path"],
                        })
                        idx += 1
                        if len(assets) >= max_results:
                            return assets
            except Exception:
                pass

        return assets

    def extract_file(self, addr, ext="bin", max_size=16 * 1024 * 1024):
        if not self.scanner:
            return None

        data = self.scanner.read(addr, max_size)
        if not data:
            return None

        # Trim by end marker
        end_marker = self.FILE_ENDS.get(ext)
        if end_marker:
            end = data.find(end_marker)
            if end > 0:
                data = data[:end + len(end_marker)]
        elif ext == "jpg":
            end = data.rfind(b"\xff\xd9")
            if end > 0:
                data = data[:end + 2]

        return data

    def save_asset(self, addr, ext, kind, output_dir):
        data = self.extract_file(addr, ext)
        if not data:
            return None

        output_dir = Path(output_dir) / kind
        output_dir.mkdir(parents=True, exist_ok=True)

        filename = f"{kind}_{addr:x}.{ext}"
        out = output_dir / filename
        out.write_bytes(data)
        return out

    def extract_all_to(self, output_dir, max_assets=100, on_progress=None):
        """Extract all assets organized by type"""
        assets = self.scan_for_assets(max_results=max_assets)
        saved = []
        failed = 0

        for i, a in enumerate(assets):
            path = self.save_asset(a["addr"], a["ext"], a["kind"], output_dir)
            if path:
                saved.append(str(path))
            else:
                failed += 1

            if on_progress:
                on_progress(i + 1, len(assets))

        # Group by kind
        by_kind = Counter(a["kind"] for a in assets)

        return {
            "total_found": len(assets),
            "saved": len(saved),
            "failed": failed,
            "by_kind": dict(by_kind),
            "output_dir": str(output_dir),
            "files": saved,
        }


class StringDecryptor:
    """Advanced string decryptor"""

    def __init__(self):
        self.cache = {}

    def try_xor_single(self, data, min_ratio=0.7):
        results = []
        for key in range(1, 256):
            decoded = bytes(b ^ key for b in data)
            ratio = sum(1 for b in decoded if 0x20 <= b < 0x7F) / len(decoded)
            if ratio >= min_ratio:
                results.append({
                    "key": key,
                    "text": decoded.decode("ascii", "ignore"),
                    "confidence": round(ratio, 3),
                })
        return sorted(results, key=lambda x: -x["confidence"])[:5]

    def try_xor_multibyte(self, data, key_max=4):
        """Try multi-byte XOR keys"""
        results = []
        for klen in range(2, key_max + 1):
            for key in range(1, 256 ** klen):
                key_bytes = key.to_bytes(klen, "little")
                decoded = bytes(data[i] ^ key_bytes[i % klen] for i in range(len(data)))
                ratio = sum(1 for b in decoded if 0x20 <= b < 0x7F) / len(decoded)
                if ratio >= 0.8:
                    results.append({
                        "key": key_bytes.hex(),
                        "text": decoded.decode("ascii", "ignore"),
                        "confidence": round(ratio, 3),
                    })
                    break
            if results:
                break
        return results[:3]

    def try_rot(self, data, min_ratio=0.7):
        results = []
        for shift in range(1, 26):
            decoded = bytes(((b - 65 + shift) % 26) + 65 if 65 <= b <= 90
                          else ((b - 97 + shift) % 26) + 97 if 97 <= b <= 122
                          else b for b in data)
            ratio = sum(1 for b in decoded if 0x20 <= b < 0x7F) / len(decoded)
            if ratio >= min_ratio:
                results.append({
                    "shift": shift,
                    "text": decoded.decode("ascii", "ignore"),
                    "confidence": round(ratio, 3),
                })
        return sorted(results, key=lambda x: -x["confidence"])[:3]

    def try_base64(self, data):
        try:
            decoded = base64.b64decode(data, validate=True)
            text = decoded.decode("utf-8", "ignore")
            ratio = sum(1 for c in text if c.isprintable()) / max(len(text), 1)
            if ratio > 0.7:
                return {"text": text, "confidence": round(ratio, 3)}
        except Exception:
            pass
        return None

    def auto_decrypt(self, data):
        """Try all methods"""
        results = {
            "xor_single": self.try_xor_single(data),
            "xor_multi": self.try_xor_multibyte(data),
            "rot": self.try_rot(data),
            "base64": self.try_base64(data),
        }
        return results
