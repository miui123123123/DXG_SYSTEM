"""
Deep Decompiler — Enhanced Ghidra + RetDec + Fusion
"""
import re
from pathlib import Path


class DeepDecompiler:
    """Better decompilation than standalone Ghidra"""

    def __init__(self, ghidra_bridge=None, retdec_bridge=None):
        self.ghidra = ghidra_bridge
        self.retdec = retdec_bridge

    # ============================================
    # ENHANCED DECOMPILATION
    # ============================================
    def decompile_enhanced(self, binary_path, output_dir=None):
        """Enhanced decompile with both engines"""
        output_dir = Path(output_dir) if output_dir else Path.cwd() / "decompiled"

        results = {
            "ghidra": None,
            "retdec": None,
            "fused": None,
        }

        # Run Ghidra
        if self.ghidra:
            try:
                results["ghidra"] = self.ghidra.decompile(
                    binary_path, output_dir / "ghidra"
                )
            except Exception as e:
                results["ghidra"] = {"error": str(e)}

        # Run RetDec
        if self.retdec:
            try:
                results["retdec"] = self.retdec.decompile(
                    binary_path, output_dir / "retdec"
                )
            except Exception as e:
                results["retdec"] = {"error": str(e)}

        # Fuse
        results["fused"] = self._fuse_results(
            output_dir / "ghidra",
            output_dir / "retdec",
            output_dir / "fused"
        )

        return results

    def _fuse_results(self, ghidra_dir, retdec_dir, output_dir):
        """Pick best from each"""
        output_dir.mkdir(parents=True, exist_ok=True)

        ghidra_files = {}
        retdec_files = {}

        if ghidra_dir.exists():
            for f in ghidra_dir.glob("*.c"):
                ghidra_files[f.stem] = f

        if retdec_dir.exists():
            for f in retdec_dir.glob("*.c"):
                retdec_files[f.stem] = f

        fused = 0
        for name in set(ghidra_files) | set(retdec_files):
            g = ghidra_files.get(name)
            r = retdec_files.get(name)

            if g and r:
                # Pick better
                best = self._pick_better(g, r)
                (output_dir / f"{name}.c").write_text(
                    best.read_text(encoding="utf-8", errors="ignore"),
                    encoding="utf-8"
                )
            elif g:
                (output_dir / f"{name}.c").write_text(
                    g.read_text(encoding="utf-8", errors="ignore"),
                    encoding="utf-8"
                )
            elif r:
                (output_dir / f"{name}.c").write_text(
                    r.read_text(encoding="utf-8", errors="ignore"),
                    encoding="utf-8"
                )
            fused += 1

        return {"fused_count": fused, "output_dir": str(output_dir)}

    def _pick_better(self, file_a, file_b):
        """Score and pick better file"""
        try:
            a = file_a.read_text(encoding="utf-8", errors="ignore")
            b = file_b.read_text(encoding="utf-8", errors="ignore")

            def score(code):
                if not code:
                    return 0
                s = 0
                s += len(re.findall(r"\bif\b", code)) * 2
                s += len(re.findall(r"\bfor\b", code)) * 2
                s += len(re.findall(r"\bwhile\b", code)) * 2
                s += len(re.findall(r"\w+\s*\(", code))
                s -= len(re.findall(r"undefined\d+", code)) * 3
                s -= len(re.findall(r"__asm", code)) * 5
                return s

            return file_a if score(a) >= score(b) else file_b
        except Exception:
            return file_a

    # ============================================
    # SMART SOURCE RECONSTRUCTION
    # ============================================
    def reconstruct_source(self, c_code):
        """Make C code more readable"""
        # Add headers
        header = """/*
 * Reconstructed by DXG
 * Generated from decompiled source
 */

#include <stdint.h>
#include <stdlib.h>
#include <string.h>

"""

        # Clean types
        cleaned = c_code
        cleaned = re.sub(r"\bundefined(\d*)\b", "int", cleaned)
        cleaned = re.sub(r"\buint(\d*)\b", r"uint\1_t", cleaned)
        cleaned = re.sub(r"\bDAT_([0-9a-fA-F]+)\b", r"data_\1", cleaned)
        cleaned = re.sub(r"\bFUN_([0-9a-fA-F]+)\b", r"func_\1", cleaned)
        cleaned = re.sub(r"\bLAB_([0-9a-fA-F]+)\b", r"label_\1", cleaned)

        # Remove redundant casts
        cleaned = re.sub(r"\(int\)\(int\)", "(int)", cleaned)

        return header + cleaned


# ============================================
# 5. BATCH DECOMPILER
# ============================================
class BatchDecompiler:
    """Decompile many functions at once"""

    def __init__(self, deep_decompiler):
        self.decompiler = deep_decompiler

    def decompile_functions(self, functions, output_dir):
        """Decompile list of functions"""
        results = []
        total = len(functions)

        for i, func in enumerate(functions):
            try:
                addr = func.get("addr")
                name = func.get("name", f"func_{i}")
                # Decompile single function
                results.append({
                    "name": name,
                    "addr": addr,
                    "status": "pending",
                })
            except Exception as e:
                results.append({"error": str(e)})

        return {"total": total, "results": results}
