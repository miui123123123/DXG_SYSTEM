"""
Demangler - Reimplements Ghidra's demangling

Supports: MSVC, Itanium C++, Rust
Reference: ghidra/Features/Decompiler/src/main/java/ghidra/app/util/demangler/
"""
import re


class Demangler:
    """Mangled name demangler"""

    def demangle(self, mangled):
        """Auto-detect and demangle"""
        if mangled.startswith("_Z"):
            return self.demangle_itanium(mangled)
        elif mangled.startswith("?"):
            return self.demangle_msvc(mangled)
        elif mangled.startswith("_R"):
            return self.demangle_rust(mangled)
        return mangled

    # ============================================
    # ITANIUM (C++ - GCC/Clang)
    # ============================================
    def demangle_itanium(self, mangled):
        """Demangle Itanium C++ ABI"""
        try:
            import subprocess
            result = subprocess.run(
                ["c++filt", mangled],
                capture_output=True, text=True, timeout=2
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
        except Exception:
            pass

        # Fallback: manual
        return self._manual_itanium(mangled)

    def _manual_itanium(self, mangled):
        """Basic manual demangling"""
        if not mangled.startswith("_Z"):
            return mangled

        code = mangled[2:]
        prefix_map = {
            "TV": "vtable for ",
            "TI": "typeinfo for ",
            "TS": "typeinfo name for ",
            "TT": "VTT for ",
        }
        for p, repl in prefix_map.items():
            if code.startswith(p):
                return repl + code[2:]

        # Nested name: N3Foo3barE
        if code.startswith("N"):
            return self._parse_nested_itanium(code[1:])

        # Simple function: 3foo
        return self._parse_simple_itanium(code)

    def _parse_nested_itanium(self, code):
        """Parse N...E nested name"""
        parts = []
        i = 0
        while i < len(code) and code[i] != "E":
            # Read length
            j = i
            while j < len(code) and code[j].isdigit():
                j += 1
            if j == i:
                break
            length = int(code[i:j])
            name = code[j:j+length]
            parts.append(name)
            i = j + length

        return "::".join(parts) if parts else code

    def _parse_simple_itanium(self, code):
        i = 0
        while i < len(code) and code[i].isdigit():
            i += 1
        if i == 0:
            return code
        length = int(code[:i])
        return code[i:i+length]

    # ============================================
    # MSVC (Windows C++)
    # ============================================
    def demangle_msvc(self, mangled):
        """Demangle MSVC C++ ABI"""
        # Try undname if available
        try:
            import subprocess
            result = subprocess.run(
                ["undname", mangled],
                capture_output=True, text=True, timeout=2
            )
            if result.returncode == 0 and result.stdout.strip():
                return result.stdout.strip()
        except Exception:
            pass

        # Fallback: manual patterns
        return self._manual_msvc(mangled)

    def _manual_msvc(self, mangled):
        """Basic MSVC demangling"""
        m = re.match(r"\?(\w+)@@", mangled)
        if m:
            return m.group(1)

        m = re.match(r"\?(\w+)@(\w+)@@", mangled)
        if m:
            return f"{m.group(2)}::{m.group(1)}"

        return mangled

    # ============================================
    # RUST
    # ============================================
    def demangle_rust(self, mangled):
        """Demangle Rust names"""
        try:
            import subprocess
            result = subprocess.run(
                ["rustfilt", mangled],
                capture_output=True, text=True, timeout=2
            )
            if result.returncode == 0:
                return result.stdout.strip()
        except Exception:
            pass

        # Fallback
        return mangled.replace("_R", "").replace("$", "::")

    def stats(self):
        return {"supported": ["itanium", "msvc", "rust"]}
