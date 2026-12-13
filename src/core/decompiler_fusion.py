"""
Decompiler Fusion - Combines Ghidra + RetDec for best results
Picks the better output for each function
"""
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class DecompilerFusion:
    """
    When you have both Ghidra and RetDec outputs,
    this picks the best one for each function.
    """

    def __init__(self, ghidra_bridge, retdec_bridge):
        self.ghidra = ghidra_bridge
        self.retdec = retdec_bridge

    def run_both(self, binary_path, output_dir=None):
        """Run both decompilers and store results"""
        output_dir = Path(output_dir) if output_dir else DXG_ROOT / "decompiled"
        output_dir.mkdir(parents=True, exist_ok=True)

        ghidra_out = output_dir / "ghidra"
        retdec_out = output_dir / "retdec"

        results = {"ghidra": None, "retdec": None}

        print("[FUSION] Running Ghidra headless...")
        ghidra_result = self.ghidra.decompile(binary_path, output_dir=ghidra_out)
        results["ghidra"] = ghidra_result

        print("[FUSION] Running RetDec...")
        retdec_result = self.retdec.decompile(binary_path, output_dir=retdec_out)
        results["retdec"] = retdec_result

        return results

    def pick_best(self, ghidra_c_file, retdec_c_file):
        """Compare two decompiled outputs and pick the better one"""
        ghidra_text = Path(ghidra_c_file).read_text(encoding="utf-8", errors="ignore")
        retdec_text = Path(retdec_c_file).read_text(encoding="utf-8", errors="ignore")

        # Score by readability
        def score(text):
            if not text:
                return 0
            s = 0
            s += len(re.findall(r"\bif\b", text)) * 2
            s += len(re.findall(r"\bfor\b", text)) * 2
            s += len(re.findall(r"\bwhile\b", text)) * 2
            s += len(re.findall(r"\breturn\b", text))
            s += len(re.findall(r"\w+\s*\(", text))  # function calls
            s -= len(re.findall(r"undefined\d+", text)) * 3
            s -= len(re.findall(r"__asm", text)) * 5
            return s

        g_score = score(ghidra_text)
        r_score = score(retdec_text)

        return {
            "winner": "ghidra" if g_score >= r_score else "retdec",
            "ghidra_score": g_score,
            "retdec_score": r_score,
            "ghidra_file": str(ghidra_c_file),
            "retdec_file": str(retdec_c_file),
        }

    def fuse_all(self, ghidra_dir, retdec_dir, output_dir=None):
        """Fuse all function files"""
        output_dir = Path(output_dir) if output_dir else DXG_ROOT / "decompiled" / "fused"
        output_dir.mkdir(parents=True, exist_ok=True)

        ghidra_files = {f.stem.split("_")[0]: f for f in Path(ghidra_dir).glob("*.c")}
        retdec_files = {f.stem: f for f in Path(retdec_dir).glob("*.c")}

        fused = []
        common = set(ghidra_files) & set(retdec_files)
        only_g = set(ghidra_files) - set(retdec_files)
        only_r = set(retdec_files) - set(ghidra_files)

        for name in common:
            picked = self.pick_best(ghidra_files[name], retdec_files[name])
            src = ghidra_files[name] if picked["winner"] == "ghidra" else retdec_files[name]
            dst = output_dir / f"{name}.c"
            dst.write_text(Path(src).read_text(encoding="utf-8", errors="ignore"),
                          encoding="utf-8")
            fused.append({"name": name, "source": picked["winner"]})

        for name in only_g:
            dst = output_dir / f"{name}.c"
            dst.write_text(Path(ghidra_files[name]).read_text(encoding="utf-8", errors="ignore"),
                          encoding="utf-8")
            fused.append({"name": name, "source": "ghidra"})

        for name in only_r:
            dst = output_dir / f"{name}.c"
            dst.write_text(Path(retdec_files[name]).read_text(encoding="utf-8", errors="ignore"),
                          encoding="utf-8")
            fused.append({"name": name, "source": "retdec"})

        return {
            "total_fused": len(fused),
            "output_dir": str(output_dir),
            "details": fused,
        }
