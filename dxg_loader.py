#!/usr/bin/env python3
"""
DXG Loader - Loads DXG class with ALL extensions
Use this instead of importing greaper.py directly
"""
import sys
import io
from pathlib import Path
from contextlib import redirect_stdout, redirect_stderr

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT / "libs"))
sys.path.insert(0, str(ROOT / "src"))


def load_dxg():
    """Load DXG class with ALL extensions loaded"""
    from rich.console import Console
    from utils.paths import DXG_ROOT

    silent = Console(file=io.StringIO())

    # Import base DXG from greaper
    import importlib.util
    spec = importlib.util.spec_from_file_location("dxg_base", str(ROOT / "greaper.py"))
    dxg_base = importlib.util.module_from_spec(spec)

    # Suppress output
    with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
        spec.loader.exec_module(dxg_base)

    DXG = dxg_base.DXG

    # Manually load ALL extensions
    extensions = [
        ("v0", "core.v0_extensions", "extend_dxg_v0"),
        ("v4", "core.v4_extensions", "extend_dxg_v4"),
        ("v5", "core.v5_extensions", "extend_dxg_v5"),
        ("v6", "core.v6_extensions", "extend_dxg_v6"),
        ("v7", "core.v7_extensions", "extend_dxg_v7"),
        ("v8", "core.v8_extensions", "extend_dxg_v8"),
        ("v9", "core.v9_extensions", "extend_dxg_v9"),
        ("v11", "core.v11_extensions", "extend_dxg_v11"),
        ("v15", "core.v15_extensions", "extend_dxg_v15"),
        ("v16", "core.v16_extensions", "extend_dxg_v16"),
        ("v19", "core.v19_extensions", "extend_dxg_v19"),
        ("v20", "core.v20_extensions", "extend_dxg_v20"),
    ]

    loaded = []
    failed = []

    for name, mod_name, fn_name in extensions:
        try:
            mod = __import__(mod_name, fromlist=[fn_name])
            fn = getattr(mod, fn_name)

            # Call with proper signature
            try:
                fn(DXG, silent, None, DXG_ROOT)
            except TypeError:
                fn(DXG, silent, None)

            loaded.append(name)
        except Exception as e:
            failed.append((name, str(e)))

    return DXG, loaded, failed


if __name__ == "__main__":
    print("Testing DXG Loader...")
    DXG, loaded, failed = load_dxg()

    dxg = DXG()
    cmds = [m for m in dir(dxg) if m.startswith("cmd_")]

    print(f"\n✓ Extensions loaded: {loaded}")
    if failed:
        print(f"❌ Failed: {failed}")
    print(f"\n✓ Total commands: {len(cmds)}")
    print()
    for c in cmds[:50]:
        print(f"  ✓ {c}")
