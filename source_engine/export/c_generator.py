"""
C Generator - Generate readable C source from analysis
المولّد النهائي الذي يجمع كل التحليلات
"""
from pathlib import Path
from typing import Dict, List


class CGenerator:
    """Generate C code from function analyses"""

    def __init__(self):
        self.includes = set()
        self.typedefs = []
        self.functions = []
        self.globals = []

    def add_include(self, header):
        self.includes.add(header)

    def add_function(self, func_analysis):
        """Add a function analysis result"""
        self.functions.append(func_analysis)

    def add_typedef(self, typedef):
        self.typedefs.append(typedef)

    def generate(self, project_name="decompiled"):
        """Generate full C source"""
        lines = []

        # Header comment
        lines.append(f"/*")
        lines.append(f" * Decompiled by DXG v20")
        lines.append(f" * Project: {project_name}")
        lines.append(f" * Functions: {len(self.functions)}")
        lines.append(f" */")
        lines.append("")

        # Includes
        default_includes = [
            "<stdint.h>",
            "<stdlib.h>",
            "<string.h>",
            "<stdio.h>",
            "<windows.h>",
        ]
        for inc in sorted(set(default_includes) | self.includes):
            lines.append(f"#include {inc}")
        lines.append("")

        # Typedefs
        if self.typedefs:
            lines.append("/* === Type Definitions === */")
            for td in self.typedefs:
                lines.append(td)
            lines.append("")

        # Globals
        if self.globals:
            lines.append("/* === Globals === */")
            for g in self.globals:
                lines.append(g)
            lines.append("")

        # Functions
        lines.append("/* === Functions === */")
        for func in self.functions:
            lines.append("")
            lines.append(self._function_to_c(func))

        return "\n".join(lines)

    def _function_to_c(self, func):
        """Convert function analysis to C"""
        lines = []

        name = func.get("name", "FUN_unknown")
        addr = func.get("addr", "0x0")
        args = func.get("args", [])
        return_type = func.get("return", "void")
        locals_ = func.get("locals", [])
        body = func.get("body", [])
        comment = func.get("comment", "")

        # Comment
        lines.append(f"/* {name} - {addr} */")
        if comment:
            lines.append(f"/* {comment} */")

        # Signature
        args_str = ", ".join(args) if args else "void"
        lines.append(f"{return_type} {name}({args_str}) {{")

        # Locals
        for local in locals_:
            lines.append(f"    {local}")

        if locals_:
            lines.append("")

        # Body        for stmt in body:
            lines.append(f"    {stmt}")

        lines.append("}")
        return "\n".join(lines)

    def save(self, output_path, project_name="decompiled"):
        """Save generated C to a file"""
        code = self.generate(project_name)
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(code, encoding="utf-8")
        return path

    def save_multi_file(self, output_dir, project_name="decompiled"):
        """Save as multiple files (one per function)"""
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        # Save each function
        for i, func in enumerate(self.functions):
            name = func.get("name", f"func_{i}")
            safe_name = "".join(c if c.isalnum() or c == "_" else "_" for c in name)
            file_path = out_dir / f"{safe_name}.c"

            content = self._function_to_c(func)
            # Add includes
            header = "#include <stdint.h>\n#include <stdlib.h>\n#include <string.h>\n\n"
            file_path.write_text(header + content, encoding="utf-8")

        # Create a project file listing all functions
        index_lines = [
            f"/* {project_name} - Function Index */",
            f"/* Total functions: {len(self.functions)} */",
            "",
        ]
        for i, func in enumerate(self.functions):
            name = func.get("name", f"func_{i}")
            addr = func.get("addr", "0x0")
            index_lines.append(f"/* {addr}  {name} */")

        (out_dir / "_index.txt").write_text(
            "\n".join(index_lines), encoding="utf-8"
        )

        return out_dir

    def stats(self):
        return {
            "functions": len(self.functions),
            "includes": len(self.includes),
            "typedefs": len(self.typedefs),
            "globals": len(self.globals),
        }
