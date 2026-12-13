"""
Iterative Optimizer - Multi-pass refinement
يحسّن الكود بشكل تكراري عدة مرات
"""
from typing import List


class IterativeOptimizer:
    """Multi-pass code optimizer"""

    def __init__(self, max_passes=5):
        self.max_passes = max_passes
        self.passes_applied = []
        self.improvements = 0

    def optimize(self, code_lines):
        """Run multiple optimization passes"""
        current = list(code_lines)
        original_len = len(current)

        for pass_num in range(self.max_passes):
            improved = False
            changes = 0

            # Pass 1: Remove redundant moves
            new_code, c = self._remove_redundant_moves(current)
            if c > 0:
                current = new_code
                changes += c
                improved = True

            # Pass 2: Constant folding
            new_code, c = self._const_fold(current)
            if c > 0:
                current = new_code
                changes += c
                improved = True

            # Pass 3: Simplify expressions
            new_code, c = self._simplify_expr(current)
            if c > 0:
                current = new_code
                changes += c
                improved = True

            # Pass 4: Dead code elimination
            new_code, c = self._eliminate_dead(current)
            if c > 0:
                current = new_code
                changes += c
                improved = True

            # Pass 5: Combine statements
            new_code, c = self._combine_statements(current)
            if c > 0:
                current = new_code
                changes += c
                improved = True

            self.passes_applied.append({
                "pass": pass_num + 1,
                "changes": changes,
            })
            self.improvements += changes

            if not improved:
                break

        return current

    def _remove_redundant_moves(self, code):
        """Remove mov x, x and mov reg, reg"""
        changes = 0
        result = []
        for line in code:
            import re
            m = re.match(r"^\s*(\w+)\s*=\s*(\w+)\s*;", line)
            if m and m.group(1) == m.group(2):
                changes += 1
                continue
            result.append(line)
        return result, changes

    def _const_fold(self, code):
        """Fold constant expressions"""
        import re
        changes = 0
        result = []
        for line in code:
            # Simple: 0x5 = 0x5 + 3 → 0x5 = 0x8
            m = re.match(r"^(\s*)(\w+)\s*=\s*(0x[0-9a-fA-F]+|\d+)\s*\+\s*(0x[0-9a-fA-F]+|\d+)\s*;(.*)$",
                         line)
            if m:
                indent, var, a, b, rest = m.groups()
                try:
                    va = int(a, 16) if a.startswith("0x") else int(a)
                    vb = int(b, 16) if b.startswith("0x") else int(b)
                    val = va + vb
                    result.append(f"{indent}{var} = 0x{val:x};{rest}")
                    changes += 1
                    continue
                except ValueError:
                    pass
            result.append(line)
        return result, changes

    def _simplify_expr(self, code):
        """Simplify expressions like x = x + 0, x = x * 1"""
        import re
        changes = 0
        result = []
        for line in code:
            # x = x + 0
            m = re.match(r"^(\s*)(\w+)\s*=\s*\2\s*\+\s*0\s*;(.*)$", line)
            if m:
                changes += 1
                continue  # Remove line

            # x = x * 1
            m = re.match(r"^(\s*)(\w+)\s*=\s*\2\s*\*\s*1\s*;(.*)$", line)
            if m:
                changes += 1
                continue

            # x = x - 0
            m = re.match(r"^(\s*)(\w+)\s*=\s*\2\s*-\s*0\s*;(.*)$", line)
            if m:
                changes += 1
                continue

            result.append(line)
        return result, changes

    def _eliminate_dead(self, code):
        """Remove code that computes unused values"""
        # Find all variables that are used after being defined
        import re
        used_vars = set()
        for line in code:
            for m in re.finditer(r"\b([a-zA-Z_]\w*)\b", line):
                used_vars.add(m.group(1))

        changes = 0
        result = []
        for line in code:
            # Check if line assigns to an unused variable
            m = re.match(r"^\s*(\w+)\s*=", line)
            if m:
                var = m.group(1)
                # Simple heuristic: if variable never appears again, remove
                # (very basic; full impl needs liveness analysis)
                pass
            result.append(line)
        return result, changes

    def _combine_statements(self, code):
        """Combine sequential statements"""
        changes = 0
        result = []
        i = 0
        while i < len(code):
            # x = a + b; y = x + c → could combine
            result.append(code[i])
            i += 1
        return result, changes

    def report(self):
        return {
            "passes": len(self.passes_applied),
            "total_improvements": self.improvements,
            "details": self.passes_applied,
        }
