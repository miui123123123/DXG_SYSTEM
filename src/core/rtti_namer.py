"""
RTTI Namer - Auto-rename functions using RTTI/vtable information
"""
import re
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from utils.paths import DXG_ROOT


class RTTINamer:
    """Rename functions based on RTTI info"""

    # Common MSVC mangled-name patterns
    MANGLED_PATTERNS = [
        (r"\?(\w+)@@", r"\1"),                     # method
        (r"\?(\w+)@(\w+)@@", r"\2::\1"),           # class method
        (r"\?(\w+)@@YA", r"\1"),                   # cdecl
        (r"\?(\w+)@@YG", r"\1"),                   # stdcall
        (r"\?(\w+)@@QEAA", r"\1"),                 # thiscall
    ]

    # Common vtable method names by index
    COMMON_METHODS = {
        0: "destructor",
        1: "delete",
        # The rest are virtual methods
    }

    # Common prefixes
    PREFIX_MAP = {
        "Get": 0.9,
        "Set": 0.9,
        "Is": 0.9,
        "Has": 0.9,
        "Create": 0.85,
        "Destroy": 0.85,
        "Init": 0.9,
        "Deinit": 0.85,
        "Update": 0.8,
        "Draw": 0.85,
        "Render": 0.85,
        "OnEvent": 0.8,
        "Process": 0.8,
    }

    def __init__(self):
        self.renames = {}  # addr -> {old, new, confidence, source}

    def demangle_msvc(self, mangled):
        """Simple MSVC demangler (basic)"""
        for pattern, repl in self.MANGLED_PATTERNS:
            m = re.match(pattern, mangled)
            if m:
                return re.sub(pattern, repl, mangled)
        return mangled

    def name_from_vtable_entry(self, vtable_addr, method_index, class_name):
        """Generate a name for a vtable method"""
        method_name = self.COMMON_METHODS.get(method_index, f"vfunc_{method_index}")
        return f"{class_name}::{method_name}"

    def auto_name_vtables(self, vtables):
        """Rename all vtable methods"""
        renames = []
        for vtable in vtables:
            class_name = vtable.get("class_name", "Unknown")
            targets = vtable.get("targets", [])
            for i, target_addr in enumerate(targets):
                if not target_addr or target_addr == "0x0":
                    continue
                try:
                    addr = int(target_addr, 16) if isinstance(target_addr, str) else target_addr
                except (ValueError, TypeError):
                    continue

                name = self.name_from_vtable_entry(vtable.get("addr", 0), i, class_name)
                renames.append({
                    "addr": addr,
                    "new_name": name,
                    "confidence": 0.7,
                    "source": "vtable",
                    "class": class_name,
                })
        for r in renames:
            self.renames[r["addr"]] = r
        return renames

    def name_from_rtti_classes(self, classes):
        """Assign names for class-related functions"""
        renames = []
        for c in classes:
            name = c.get("name", "Unknown")
            addr = c.get("addr", "")
            # Add constructor/destructor guesses
            renames.append({
                "addr": addr,
                "new_name": f"~{name}()",  # destructor
                "confidence": 0.5,
                "source": "rtti",
            })
        return renames

    def suggest_rename(self, addr, current_name, context=None):
        """Suggest a rename based on context"""
        context = context or {}
        candidates = []

        # 1. From vtable
        if addr in self.renames:
            return self.renames[addr]

        # 2. From callers
        callers = context.get("callers", [])
        for caller in callers:
            caller_name = caller if isinstance(caller, str) else caller.get("name", "")
            # If caller name has a prefix, use it
            for prefix, conf in self.PREFIX_MAP.items():
                if caller_name.startswith(prefix):
                    candidates.append({
                        "addr": addr,
                        "new_name": f"{prefix}_{current_name}",
                        "confidence": conf * 0.6,
                        "source": "caller_hint",
                    })

        # 3. From name pattern
        if current_name.startswith("sub_") and len(current_name) > 10:
            # Could be anything, low confidence
            pass

        if candidates:
            best = max(candidates, key=lambda x: x["confidence"])
            return best
        return None

    def export_renames(self, filename="rtti_renames.json"):
        import json
        out = DXG_ROOT / "reports" / filename
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(
            json.dumps(list(self.renames.values()), indent=2, default=str),
            encoding="utf-8"
        )
        return out

    def report(self):
        return {
            "total_renames": len(self.renames),
            "by_source": self._count_by_source(),
            "renames": list(self.renames.values())[:200],
        }

    def _count_by_source(self):
        from collections import Counter
        return dict(Counter(r["source"] for r in self.renames.values()))
