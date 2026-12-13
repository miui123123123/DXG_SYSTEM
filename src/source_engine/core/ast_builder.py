"""
AST Builder - Builds Abstract Syntax Tree from CFG
يحول CFG إلى شجرة برمجية
"""
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any


# ============================================
# AST NODES
# ============================================
@dataclass
class ASTNode:
    kind: str = ""
    children: List['ASTNode'] = field(default_factory=list)
    value: Any = None


@dataclass
class Expr(ASTNode):
    """Expression node"""
    pass


@dataclass
class Statement(ASTNode):
    """Statement node"""
    pass


class ASTBuilder:
    """Build AST from CFG"""

    def __init__(self):
        self.var_counter = 0
        self.label_counter = 0

    def new_var(self, prefix="var"):
        self.var_counter += 1
        return f"{prefix}{self.var_counter}"

    def new_label(self, prefix="L"):
        self.label_counter += 1
        return f"{prefix}{self.label_counter}"

    # ============================================
    # MAIN BUILDER
    # ============================================
    def build(self, cfg, function_name="FUN_unknown"):
        """Build AST from CFG"""
        if not cfg or not cfg.blocks:
            return ASTNode(kind="function", value=function_name)

        ast = ASTNode(kind="function", value=function_name)
        ast.children = []

        # Build structured code from blocks
        visited = set()
        structured = self._structure(cfg, cfg.entry, visited, 0)

        # Wrap in function body
        body = ASTNode(kind="block")
        body.children = structured
        ast.children.append(body)

        return ast

    def _structure(self, cfg, block_id, visited, depth=0):
        """Convert CFG to structured statements"""
        if block_id is None or block_id in visited or depth > 100:
            return []
        visited.add(block_id)

        block = cfg.blocks.get(block_id)
        if not block:
            return []

        stmts = []

        # Convert block instructions to statements
        stmts.extend(self._instructions_to_stmts(block.instructions))

        # Handle successors
        succs = block.successors

        if block.jump_type == "ret":
            # End of function
            stmts.append(ASTNode(kind="return"))

        elif block.jump_type == "uncond":
            # Follow unconditionally
            if succs:
                stmts.extend(self._structure(cfg, succs[0], visited, depth + 1))

        elif block.jump_type == "cond" and len(succs) >= 2:
            # If/Else structure
            if_node = ASTNode(kind="if")
            if_node.value = self._extract_condition(block)

            # Then branch
            then_stmts = self._structure(cfg, succs[1], visited.copy(), depth + 1)
            then_block = ASTNode(kind="then")
            then_block.children = then_stmts
            if_node.children.append(then_block)

            # Else branch
            if len(succs) > 2:
                else_stmts = self._structure(cfg, succs[2], visited.copy(), depth + 1)
                else_block = ASTNode(kind="else")
                else_block.children = else_stmts
                if_node.children.append(else_block)

            stmts.append(if_node)

            # Continue from where we fell through
            if succs:
                # Continue with non-visited branch
                for s in succs:
                    if s not in visited:
                        stmts.extend(self._structure(cfg, s, visited, depth + 1))

        else:
            # Fallthrough
            if succs:
                stmts.extend(self._structure(cfg, succs[0], visited, depth + 1))

        return stmts

    def _instructions_to_stmts(self, instructions):
        """Convert asm instructions to AST statements"""
        stmts = []
        for line in instructions:
            stmt = self._asm_to_stmt(line)
            if stmt:
                stmts.append(stmt)
        return stmts

    def _asm_to_stmt(self, line):
        """Convert one asm line to statement"""
        import re
        m = re.match(r"^(0x[0-9a-fA-F]+):\s+(\S+)\s*(.*)$", line.strip())
        if not m:
            return None

        addr = m.group(1)
        mnem = m.group(2).lower()
        ops = m.group(3).strip()

        # Skip NOPs and stack setup
        if mnem in ("nop", "int3", "push", "pop"):
            if mnem == "push" and ops:
                # Keep important pushes
                pass
            else:
                return None
        if mnem in ("leave",):
            return None

        # Skip common prologue
        if mnem == "mov" and ops.startswith("rbp,"):
            return None
        if mnem == "sub" and ops.startswith("rsp,"):
            return None

        stmt = ASTNode(kind="asm")
        stmt.value = {"addr": addr, "mnem": mnem, "ops": ops}
        return stmt

    def _extract_condition(self, block):
        """Extract condition from a block"""
        # Look for cmp/test before jump
        for line in reversed(block.instructions):
            import re
            m = re.match(r"^(0x[0-9a-fA-F]+):\s+(\S+)\s*(.*)$", line.strip())
            if not m:
                continue
            mnem = m.group(2).lower()
            ops = m.group(3).strip()
            if mnem in ("cmp", "test"):
                return {"type": mnem, "ops": ops}
        return {"type": "unknown", "ops": ""}

    # ============================================
    # TO C CODE
    # ============================================
    def to_c(self, ast_node, indent=0):
        """Convert AST to C code"""
        lines = []
        prefix = "    " * indent

        if ast_node.kind == "function":
            lines.append(f"// Function: {ast_node.value}")
            lines.append(f"void {ast_node.value}() {{")
            for child in ast_node.children:
                lines.extend(self.to_c(child, indent + 1))
            lines.append("}")

        elif ast_node.kind == "block":
            for child in ast_node.children:
                lines.extend(self.to_c(child, indent))

        elif ast_node.kind == "if":
            cond = self._cond_to_c(ast_node.value)
            lines.append(f"{prefix}if ({cond}) {{")
            for child in ast_node.children:
                if child.kind == "then":
                    for c in child.children:
                        lines.extend(self.to_c(c, indent + 1))
            # Else
            has_else = any(c.kind == "else" for c in ast_node.children)
            if has_else:
                lines.append(f"{prefix}}} else {{")
                for child in ast_node.children:
                    if child.kind == "else":
                        for c in child.children:
                            lines.extend(self.to_c(c, indent + 1))
            lines.append(f"{prefix}}}")

        elif ast_node.kind == "return":
            lines.append(f"{prefix}return;")

        elif ast_node.kind == "asm":
            info = ast_node.value
            c_line = self._asm_to_c(info)
            if c_line:
                lines.append(f"{prefix}{c_line}  // 0x{info['addr']}")

        elif ast_node.kind == "var_decl":
            lines.append(f"{prefix}{ast_node.value};")

        return lines

    def _cond_to_c(self, cond):
        """Convert condition to C"""
        if not cond:
            return "/* condition */"
        t = cond.get("type")
        ops = cond.get("ops", "")
        if t == "cmp":
            parts = [p.strip() for p in ops.split(",")]
            if len(parts) == 2:
                return f"{parts[0]} == {parts[1]}"
        if t == "test":
            parts = [p.strip() for p in ops.split(",")]
            if len(parts) == 2:
                return f"({parts[0]} & {parts[1]}) != 0"
        return "/* unknown condition */"

    def _asm_to_c(self, info):
        """Convert asm info to C line"""
        mnem = info["mnem"]
        ops = info["ops"]

        if mnem == "mov":
            parts = [p.strip() for p in ops.split(",")]
            if len(parts) == 2:
                return f"{parts[0]} = {parts[1]};"
        elif mnem == "add":
            parts = [p.strip() for p in ops.split(",")]
            if len(parts) == 2:
                return f"{parts[0]} += {parts[1]};"
        elif mnem == "sub":
            parts = [p.strip() for p in ops.split(",")]
            if len(parts) == 2:
                return f"{parts[0]} -= {parts[1]};"
        elif mnem == "xor":
            parts = [p.strip() for p in ops.split(",")]
            if len(parts) == 2:
                if parts[0] == parts[1]:
                    return f"{parts[0]} = 0;"
                return f"{parts[0]} ^= {parts[1]};"
        elif mnem == "lea":
            parts = [p.strip() for p in ops.split(",")]
            if len(parts) == 2:
                return f"{parts[0]} = &{parts[1]};"
        elif mnem == "call":
            target = ops.split()[0] if ops else "?"
            return f"{target}();"
        elif mnem == "jmp":
            return f"goto {ops};"
        elif mnem in ("je", "jz"):
            return f"if (/* equal */) goto {ops};"
        elif mnem in ("jne", "jnz"):
            return f"if (/* not equal */) goto {ops};"
        elif mnem == "cmp":
            return f"/* cmp {ops} */"
        elif mnem == "test":
            return f"/* test {ops} */"
        elif mnem == "inc":
            return f"{ops}++;"
        elif mnem == "dec":
            return f"{ops}--;"
        elif mnem == "mul":
            return f"/* mul {ops} */"
        elif mnem == "imul":
            parts = [p.strip() for p in ops.split(",")]
            if len(parts) == 2:
                return f"{parts[0]} *= {parts[1]};"
            return f"/* imul {ops} */"
        elif mnem == "shl":
            parts = [p.strip() for p in ops.split(",")]
            if len(parts) == 2:
                return f"{parts[0]} <<= {parts[1]};"
        elif mnem == "shr":
            parts = [p.strip() for p in ops.split(",")]
            if len(parts) == 2:
                return f"{parts[0]} >>= {parts[1]};"
        elif mnem == "and":
            parts = [p.strip() for p in ops.split(",")]
            if len(parts) == 2:
                return f"{parts[0]} &= {parts[1]};"
        elif mnem == "or":
            parts = [p.strip() for p in ops.split(",")]
            if len(parts) == 2:
                return f"{parts[0]} |= {parts[1]};"
        elif mnem == "ret":
            return "return;"

        return None
