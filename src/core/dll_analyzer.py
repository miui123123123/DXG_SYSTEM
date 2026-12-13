"""
DLL Analyzer - Complete DLL analysis
"""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class DLLAnalyzer:
    def __init__(self):
        self.results = {}

    def analyze_dll(self, dll_path):
        """Complete analysis of a single DLL"""
        dll_path = Path(dll_path)
        if not dll_path.exists():
            return {"error": f"Not found: {dll_path}"}

        result = {
            "path": str(dll_path),
            "name": dll_path.name,
            "size": dll_path.stat().st_size,
            "exports": [],
            "imports": [],
            "sections": [],
            "resources": [],
            "strings": [],
            "metadata": {},
        }

        try:
            import pefile
            pe = pefile.PE(str(dll_path), fast_load=False)

            # Metadata
            result["metadata"] = {
                "machine": hex(pe.FILE_HEADER.Machine),
                "timestamp": pe.FILE_HEADER.TimeDateStamp,
                "is_dll": bool(pe.FILE_HEADER.Characteristics & 0x2000),
                "image_base": hex(pe.OPTIONAL_HEADER.ImageBase),
                "entry_point": hex(pe.OPTIONAL_HEADER.AddressOfEntryPoint),
                "dll_characteristics": hex(pe.OPTIONAL_HEADER.DllCharacteristics),
            }

            # Sections
            for sec in pe.sections:
                result["sections"].append({
                    "name": sec.Name.decode("utf-8", "ignore").rstrip("\x00"),
                    "va": hex(sec.VirtualAddress),
                    "vsize": sec.Misc_VirtualSize,
                    "rawsize": sec.SizeOfRawData,
                    "entropy": round(sec.get_entropy(), 3),
                })

            # Exports
            if hasattr(pe, "DIRECTORY_ENTRY_EXPORT"):
                for e in pe.DIRECTORY_ENTRY_EXPORT.symbols:
                    result["exports"].append({
                        "name": e.name.decode() if e.name else f"ord{e.ordinal}",
                        "ordinal": e.ordinal,
                        "addr": hex(e.address) if e.address else "forwarded",
                    })

            # Imports
            if hasattr(pe, "DIRECTORY_ENTRY_IMPORT"):
                for imp in pe.DIRECTORY_ENTRY_IMPORT:
                    dll_name = imp.dll.decode("utf-8", "ignore")
                    funcs = []
                    for f in imp.imports:
                        if f.name:
                            funcs.append({
                                "name": f.name.decode("utf-8", "ignore"),
                                "addr": hex(f.address) if f.address else "",
                            })
                    result["imports"].append({
                        "dll": dll_name,
                        "functions": funcs,
                    })

            # Resources
            if hasattr(pe, "DIRECTORY_ENTRY_RESOURCE"):
                for res in pe.DIRECTORY_ENTRY_RESOURCE.entries:
                    try:
                        result["resources"].append({
                            "id": res.id if hasattr(res, "id") else None,
                            "name": str(res.name) if hasattr(res, "name") else None,
                            "type": res.struct.Id,
                        })
                    except Exception:
                        pass

            # Strings
            data = dll_path.read_bytes()
            import re
            for m in re.finditer(rb"[\x20-\x7E]{6,100}", data):
                s = m.group().decode("ascii", "ignore")
                result["strings"].append(s)
                if len(result["strings"]) >= 2000:
                    break

        except Exception as e:
            result["error"] = str(e)

        self.results[dll_path.name] = result
        return result

    def analyze_all_dlls(self, dll_paths, game_folder, progress_cb=None):
        """Analyze multiple DLLs and save to game folder"""
        cb = progress_cb or (lambda m: print(m))
        game_folder = Path(game_folder)
        dlls_dir = game_folder / "dlls"
        dlls_dir.mkdir(parents=True, exist_ok=True)

        for i, dll in enumerate(dll_paths):
            dll_name = Path(dll).stem
            cb(f"[DLL {i+1}/{len(dll_paths)}] {dll_name}...")
            result = self.analyze_dll(dll)

            out_dir = dlls_dir / dll_name
            out_dir.mkdir(parents=True, exist_ok=True)
            (out_dir / "analysis.json").write_text(
                json.dumps(result, indent=2, default=str),
                encoding="utf-8"
            )

        # Summary
        summary = {
            "total_dlls": len(dll_paths),
            "analyzed": len(self.results),
            "details": {name: {
                "exports": len(r.get("exports", [])),
                "imports": len(r.get("imports", [])),
                "size": r.get("size", 0),
                "error": r.get("error"),
            } for name, r in self.results.items()},
        }
        (dlls_dir / "summary.json").write_text(
            json.dumps(summary, indent=2, default=str),
            encoding="utf-8"
        )
        return summary

    def extract_all_exports(self, dll_paths):
        """Get all exports from all DLLs in one dict"""
        all_exports = {}
        for dll in dll_paths:
            r = self.analyze_dll(dll)
            name = Path(dll).stem
            all_exports[name] = r.get("exports", [])
        return all_exports
