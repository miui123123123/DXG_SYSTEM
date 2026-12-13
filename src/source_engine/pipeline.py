"""
Source Engine Pipeline - Full pipeline with REAL name extraction
"""
import time
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from source_engine.core.cfg_recovery import CFGRecovery
from source_engine.core.ast_builder import ASTBuilder
from source_engine.core.ssa_transform import SSATransformer
from source_engine.core.dfg_recovery import DataFlowGraph
from source_engine.core.var_recovery import VariableRecovery
from source_engine.core.loop_recovery import LoopRecovery
from source_engine.core.condition_recovery import ConditionRecovery
from source_engine.core.struct_recovery import StructRecovery
from source_engine.core.type_engine import TypeEngine
from source_engine.refinement.iterative_optimizer import IterativeOptimizer
from source_engine.semantic.name_recovery import NameRecovery
from source_engine.semantic.magic_strings import MagicStrings
from source_engine.semantic.rtti_linker import RTTILinker
from source_engine.export.c_generator import CGenerator


class SourceEngine:
    """Full source reconstruction pipeline with REAL names"""

    def __init__(self):
        self.cfg_recovery = CFGRecovery()
        self.ast_builder = ASTBuilder()
        self.ssa = SSATransformer()
        self.dfg = DataFlowGraph()
        self.var_recovery = VariableRecovery()
        self.loop_recovery = LoopRecovery()
        self.cond_recovery = ConditionRecovery()
        self.struct_recovery = StructRecovery()
        self.type_engine = TypeEngine()
        self.optimizer = IterativeOptimizer()

        # Semantic
        self.magic_strings = MagicStrings()
        self.rtti_linker = RTTILinker()
        self.namer = NameRecovery()
        self.namer.set_rtti_linker(self.rtti_linker)

        self.c_gen = CGenerator()

    # ============================================
    # NAME DISCOVERY
    # ============================================
    def discover_real_names(self, scanner, symbols=None, rtti_classes=None,
                             function_addrs=None, xrefs=None):
        """
        Discover real names from binary using ALL sources.
        Returns dict: {func_addr: {name, source, confidence}}
        """
        # 1. From RTTI
        if rtti_classes:
            self.rtti_linker.add_from_rtti(rtti_classes)

        # 2. From symbols
        if symbols:
            self.rtti_linker.add_from_symbols(symbols)

        # 3. From magic strings (needs XRefs + function_addrs)
        if scanner and function_addrs and xrefs:
            strings = self.magic_strings.scan_strings(scanner)
            self.magic_strings.find_source_files(strings)
            self.magic_strings.find_function_candidates(strings)
            self.magic_strings.find_class_names(strings, symbols)

            # Link to functions
            linked, raw = self.magic_strings.link_to_functions(xrefs, function_addrs)
            resolved = self.magic_strings.resolve_names(linked)

            self.rtti_linker.add_from_magic_strings(resolved)

            # Source file based renaming
            source_based = self.magic_strings.name_by_source_file(xrefs, function_addrs)
            self.rtti_linker.add_from_source_files(source_based)

        return self.rtti_linker.resolve_all()

    # ============================================
    # PROCESS FUNCTION
    # ============================================
    def process_function(self, asm_lines, func_addr=0, func_name=None):
        """Process a single function"""
        start = time.time()

        cfg = self.cfg_recovery.build_cfg(asm_lines, func_addr)
        instructions = self.cfg_recovery.parse_asm(asm_lines)
        ssa_insns, current_values = self.ssa.transform(instructions)
        self.dfg.build_from_ssa(ssa_insns)

        variables = self.var_recovery.recover(instructions)
        self.var_recovery.suggest_names()

        loops = self.loop_recovery.find_loops(cfg)
        structs = self.struct_recovery.recover(instructions)

        for idx, insn in enumerate(instructions):
            self.type_engine.analyze_instruction(
                idx, insn.get("mnem", ""), insn.get("ops", "")
            )
        types = self.type_engine.infer_all()

        if not func_name:
            func_name = f"FUN_{func_addr:x}"

        ast = self.ast_builder.build(cfg, func_name)
        c_lines = self.ast_builder.to_c(ast)
        optimized = self.optimizer.optimize(c_lines)

        # ===== REAL NAME (not guessed) =====
        real_name = self.namer.recover_real_name(func_addr, func_name)
        if real_name:
            func_name = real_name["name"]
            name_source = real_name["source"]
            name_confidence = real_name["confidence"]
        else:
            # Fallback to guessing
            suggestion = self.namer.suggest_function_name([], [], len(instructions))
            if func_name.startswith("FUN_"):
                func_name = suggestion["name"]
            name_source = suggestion["source"]
            name_confidence = suggestion["confidence"]

        elapsed = time.time() - start

        return {
            "name": func_name,
            "name_source": name_source,
            "name_confidence": name_confidence,
            "addr": hex(func_addr),
            "cfg": cfg,
            "instructions": instructions,
            "ssa": ssa_insns,
            "variables": variables,
            "loops": loops,
            "structs": structs,
            "types": types,
            "code": optimized,
            "elapsed": elapsed,
        }

    def process_functions(self, functions_asm):
        results = []
        for func in functions_asm:
            result = self.process_function(
                func.get("asm_lines", []),
                func.get("addr", 0),
                func.get("name"),
            )
            results.append(result)
        return results

    def generate_c(self, results, project_name="decompiled"):
        for result in results:
            func_analysis = {
                "name": result["name"],
                "addr": result["addr"],
                "args": [],
                "return": "void",
                "locals": self.var_recovery.to_c_declarations(),
                "body": result["code"],
                "comment": f"Source: {result.get('name_source', '?')} "
                           f"(conf: {result.get('name_confidence', 0):.2f})",
            }
            self.c_gen.add_function(func_analysis)
        return self.c_gen.generate(project_name)

    def save(self, results, output_dir, project_name="decompiled"):
        out_dir = Path(output_dir)
        out_dir.mkdir(parents=True, exist_ok=True)

        for result in results:
            func_analysis = {
                "name": result["name"],
                "addr": result["addr"],
                "args": [],
                "return": "void",
                "locals": self.var_recovery.to_c_declarations(),
                "body": result["code"],
                "comment": f"Source: {result.get('name_source', '?')}",
            }
            self.c_gen.add_function(func_analysis)

        return self.c_gen.save_multi_file(out_dir, project_name)

    def report(self):
        return {
            "ssa": self.ssa.stats(),
            "dfg": self.dfg.stats(),
            "variables": self.var_recovery.stats(),
            "structs": self.struct_recovery.stats(),
            "types": self.type_engine.stats(),
            "optimizer": self.optimizer.report(),
            "c_generator": self.c_gen.stats(),
            "rtti_linker": self.rtti_linker.report(),
            "magic_strings": self.magic_strings.report(),
        }
