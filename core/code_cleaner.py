"""
Code Cleaner - Cleans decompiled code into readable C
"""
import re
from pathlib import Path


class CodeCleaner:
    """Cleans Ghidra/RetDec output to make it readable"""

    # Common junk patterns
    JUNK_PATTERNS = [
        (r"\bundefined\d*\b", "void"),
        (r"\b_?u?int\d*\b", "int"),
        (r"\buint\d*_t\b", "uint32_t"),
        (r"\bcode\s*\*\b", "void*"),
        (r"\bDAT_[0-9a-fA-F]+\b", "DATA"),
        (r"\bUNK_[0-9a-fA-F]+\b", "UNKNOWN"),
        (r"__asm\{[^}]*\}", "/* asm removed */"),
        (r"\bthunk_FUN_[0-9a-fA-F]+\b", "thunk"),
        (r"\bFUN_[0-9a-fA-F]+\b", "FUNC"),
    ]

    # Type fixes
    TYPE_FIXES = [
        (r"\bparam_\d+\b", "arg"),
        (r"\biVar\d+\b", "i"),
        (r"\buVar\d+\b", "u"),
        (r"\blVar\d+\b", "l"),
        (r"\bcVar\d+\b", "c"),
        (r"\buStack_[0-9a-fA-F]+\b", "stack_buf"),
        (r"\bauStack_[0-9a-fA-F]+\b", "stack_array"),
        (r"\blocal_[0-9a-fA-F]+\b", "local"),
    ]

    def __init__(self):
        self.stats = {"processed": 0, "lines_removed": 0, "renamed": 0}

    def clean_text(self, code):
        """Clean a C source text"""
        original_len = len(code)

        # Remove long comments
        code = re.sub(r"/\*[\s\S]{500,}?\*/", "/* long comment removed */", code)

        # Apply junk patterns
        for pattern, replacement in self.JUNK_PATTERNS:
            code, count = re.subn(pattern, replacement, code)
            self.stats["renamed"] += count

        # Apply type fixes
        for pattern, replacement in self.TYPE_FIXES:
            code, count = re.subn(pattern, replacement, code)
            self.stats["renamed"] += count

        # Remove consecutive blank lines
        code = re.sub(r"\n{3,}", "\n\n", code)

        # Trim trailing whitespace per line
        code = "\n".join(line.rstrip() for line in code.split("\n"))

        self.stats["processed"] += 1
        self.stats["lines_removed"] += (original_len - len(code)) // 80

        return code

    def clean_file(self, in_path, out_path=None):
        """Clean a single file"""
        in_path = Path(in_path)
        if out_path is None:
            out_path = in_path.parent / (in_path.stem + "_clean.c")

        try:
            code = in_path.read_text(encoding="utf-8", errors="ignore")
        except Exception as e:
            return {"error": str(e)}

        cleaned = self.clean_text(code)
        Path(out_path).write_text(cleaned, encoding="utf-8")
        return {"input": str(in_path), "output": str(out_path),
                "original_size": len(code), "clean_size": len(cleaned)}

    def clean_directory(self, in_dir, out_dir):
        """Clean all .c files in a directory"""
        in_dir = Path(in_dir)
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        results = []
        for f in in_dir.glob("*.c"):
            out = out_dir / f.name
            r = self.clean_file(f, out)
            results.append(r)
        return results
