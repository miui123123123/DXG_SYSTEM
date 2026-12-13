"""
Script Parser - Understands what a script does
"""
import re
from pathlib import Path
from dataclasses import dataclass, field
from typing import List, Dict, Optional


@dataclass
class ScriptIntent:
    """What the script intends to do"""
    name: str = ""
    description: str = ""
    actions: List[Dict] = field(default_factory=list)
    apis_used: List[str] = field(default_factory=list)
    targets: List[str] = field(default_factory=list)
    complexity: str = "simple"  # simple, moderate, complex
    side_effects: List[str] = field(default_factory=list)
    confidence: float = 0.5


class ScriptParser:
    """Parse Python/IDA scripts and understand them"""

    # IDA/Ghidra API patterns
    API_CATEGORIES = {
        "reading": [
            r"get_bytes", r"get_byte", r"get_word", r"get_dword", r"get_qword",
            r"get_strlit_contents", r"get_string",
            r"read_memory", r"get_original_byte", r"get_wide_byte",
        ],
        "writing": [
            r"set_name", r"patch_byte", r"patch_bytes", r"patch_word",
            r"patch_dword", r"patch_qword", r"write_memory",
            r"set_cmt", r"set_func_flags",
        ],
        "navigation": [
            r"jumpto", r"Jump", r"get_screen_ea", r"here",
            r"get_func_attr", r"get_func_name", r"get_name",
        ],
        "function_ops": [
            r"add_func", r"del_func", r"get_func\b",
            r"Functions", r"Heads", r"Segments",
        ],
        "iteration": [
            r"Functions\(", r"Names\(", r"Segments\(",
            r"Strings\(", r"XrefsTo", r"XrefsFrom",
        ],
        "analysis": [
            r"decompile", r"generate_disasm_line", r"print_insn_mnem",
            r"get_segm_name", r"get_segm_start", r"get_segm_end",
        ],
        "ui": [
            r"ask_str", r"ask_int", r"ask_yn", r"Warning", r"msg",
            r"information", r"error",
        ],
        "searching": [
            r"find_binary", r"find_text", r"find_bytes",
        ],
    }

    # Intent patterns
    INTENT_PATTERNS = {
        "extract_strings": [
            r"Strings\(", r"get_strlit", r"strings",
        ],
        "list_functions": [
            r"Functions\(", r"for.*Functions",
        ],
        "rename_function": [
            r"set_name", r"rename",
        ],
        "patch_memory": [
            r"patch_byte", r"patch_bytes", r"patch_word",
        ],
        "dump_memory": [
            r"get_bytes.*for", r"hexdump", r"for.*range.*get_byte",
        ],
        "find_xrefs": [
            r"XrefsTo", r"XrefsFrom", r"CodeRefsTo", r"DataRefsTo",
        ],
        "disassemble": [
            r"generate_disasm", r"print_insn",
        ],
        "decompile": [
            r"decompile",
        ],
        "search_pattern": [
            r"find_binary", r"find_bytes", r"search",
        ],
        "export_data": [
            r"json\.dump", r"write_text", r"json\.dumps",
        ],
        "analyze": [
            r"analysis", r"auto_wait",
        ],
    }

    def __init__(self):
        pass

    def parse(self, code: str, filename: str = "") -> ScriptIntent:
        """Parse script and return intent"""
        intent = ScriptIntent()

        # Name from filename or first docstring
        if filename:
            intent.name = Path(filename).stem
        else:
            docstring = self._extract_docstring(code)
            if docstring:
                intent.name = docstring.split("\n")[0][:60]

        # Description from docstring
        docstring = self._extract_docstring(code)
        if docstring:
            intent.description = docstring[:300]

        # Find all APIs
        intent.apis_used = self._find_apis(code)

        # Categorize APIs
        categories = self._categorize_apis(intent.apis_used)

        # Detect intent
        intent.actions = self._detect_intents(code, categories)

        # Complexity
        intent.complexity = self._estimate_complexity(code)

        # Side effects
        intent.side_effects = self._find_side_effects(code)

        # Confidence
        intent.confidence = min(0.9, 0.3 + len(intent.apis_used) * 0.05)

        return intent

    def _extract_docstring(self, code: str) -> str:
        """Extract module docstring"""
        m = re.search(r'"""([^"]+)"""', code, re.DOTALL)
        if m:
            return m.group(1).strip()
        m = re.search(r"'''([^']+)'''", code, re.DOTALL)
        if m:
            return m.group(1).strip()
        return ""

    def _find_apis(self, code: str) -> List[str]:
        """Find all API calls"""
        apis = set()

        for category, patterns in self.API_CATEGORIES.items():
            for pattern in patterns:
                for m in re.finditer(rf"\b{pattern}\b", code):
                    apis.add(m.group(0))

        # Also look for ida_* modules
        for m in re.finditer(r"\b(idc|idaapi|idautils|ida_bytes|ida_funcs|ida_name|ida_kernwin|ida_lines|ida_segment|ida_ida)\b", code):
            apis.add(m.group(0))

        return sorted(apis)

    def _categorize_apis(self, apis: List[str]) -> Dict[str, List[str]]:
        """Categorize found APIs"""
        categorized = {}

        for category, patterns in self.API_CATEGORIES.items():
            category_apis = []
            for api in apis:
                for pattern in patterns:
                    if re.match(pattern, api):
                        category_apis.append(api)
                        break
            if category_apis:
                categorized[category] = category_apis

        return categorized

    def _detect_intents(self, code: str, categories: Dict) -> List[Dict]:
        """Detect what the script intends to do"""
        actions = []

        for intent, patterns in self.INTENT_PATTERNS.items():
            score = 0
            matches = []

            for pattern in patterns:
                for m in re.finditer(pattern, code):
                    score += 1
                    matches.append(m.group(0))

            if score > 0:
                actions.append({
                    "intent": intent,
                    "score": score,
                    "matches": list(set(matches))[:5],
                    "description": self._describe_intent(intent),
                })

        # Sort by score
        actions.sort(key=lambda x: -x["score"])
        return actions

    def _describe_intent(self, intent: str) -> str:
        """Describe intent in Arabic + English"""
        descriptions = {
            "extract_strings": "استخراج كل النصوص من الذاكرة",
            "list_functions": "عرض كل الدوال",
            "rename_function": "تسمية الدوال",
            "patch_memory": "تعديل الذاكرة (patch)",
            "dump_memory": "تفريغ منطقة من الذاكرة",
            "find_xrefs": "إيجاد المراجع (XRefs)",
            "disassemble": "تفكيك الكود",
            "decompile": "إعادة بناء الكود",
            "search_pattern": "البحث عن نمط",
            "export_data": "تصدير البيانات",
            "analyze": "تحليل عام",
        }
        return descriptions.get(intent, intent)

    def _estimate_complexity(self, code: str) -> str:
        """Estimate script complexity"""
        lines = len(code.split("\n"))
        functions = len(re.findall(r"\bdef\s+\w+", code))
        loops = len(re.findall(r"\b(for|while)\s+", code))
        imports = len(re.findall(r"^\s*import\s+", code, re.M))

        total = lines + functions * 5 + loops * 3 + imports * 2

        if total < 50:
            return "simple"
        elif total < 200:
            return "moderate"
        else:
            return "complex"

    def _find_side_effects(self, code: str) -> List[str]:
        """Find side effects"""
        effects = []

        if re.search(r"patch_\w+", code):
            effects.append("Modifies memory")
        if re.search(r"set_name", code):
            effects.append("Renames functions")
        if re.search(r"json\.dump|write_text|open\(", code):
            effects.append("Writes to file")
        if re.search(r"system\(|subprocess", code):
            effects.append("⚠ Executes system commands")
        if re.search(r"exit\(|quit\(", code):
            effects.append("Exits program")

        return effects
