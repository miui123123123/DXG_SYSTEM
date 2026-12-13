"""
Loop Recovery - Detect and structure loops
يكتشف الحلقات ويعيد بنائها
"""
from dataclasses import dataclass, field
from typing import List, Dict, Set


@dataclass
class Loop:
    """A detected loop"""
    header: int  # block id
    body: List[int] = field(default_factory=list)
    exit_blocks: List[int] = field(default_factory=list)
    loop_type: str = "unknown"  # "while", "do-while", "for", "infinite"
    condition: str = ""
    induction_var: str = ""


class LoopRecovery:
    """Detect loops in CFG"""

    def __init__(self):
        pass

    def find_loops(self, cfg):
        """Find all loops using dominator analysis"""
        if not cfg or not cfg.blocks:
            return []

        # Compute dominators
        doms = self._compute_dominators(cfg)

        # Find back edges (edges from a node to its dominator)
        back_edges = []
        for bid, block in cfg.blocks.items():
            for succ in block.successors:
                if succ in doms.get(bid, set()):
                    back_edges.append((bid, succ))

        # Each back edge defines a loop
        loops = []
        for (from_id, to_id) in back_edges:
            body = self._find_loop_body(cfg, from_id, to_id)
            loop = Loop(
                header=to_id,
                body=sorted(body),
            )
            loop.exit_blocks = self._find_exit_blocks(cfg, body)
            loop.loop_type = self._classify_loop(cfg, loop)
            loops.append(loop)

        return loops

    def _compute_dominators(self, cfg):
        """Compute dominator sets"""
        all_blocks = set(cfg.blocks.keys())
        if not all_blocks:
            return {}

        entry = cfg.entry if cfg.entry is not None else 0

        doms = {bid: set(all_blocks) for bid in all_blocks}
        doms[entry] = {entry}

        changed = True
        iterations = 0
        while changed and iterations < 100:
            changed = False
            iterations += 1

            for bid in all_blocks:
                if bid == entry:
                    continue
                block = cfg.blocks[bid]
                if not block.predecessors:
                    new_dom = {bid}
                else:
                    new_dom = {bid} | set.intersection(
                        *(doms.get(p, set()) for p in block.predecessors)
                    ) if block.predecessors else {bid}

                if new_dom != doms[bid]:
                    doms[bid] = new_dom
                    changed = True

        return doms

    def _find_loop_body(self, cfg, from_id, to_id):
        """Find all blocks in the loop"""
        body = {to_id, from_id}
        stack = [from_id]

        while stack:
            bid = stack.pop()
            block = cfg.blocks.get(bid)
            if not block:
                continue
            for pred in block.predecessors:
                if pred not in body:
                    body.add(pred)
                    stack.append(pred)

        return body

    def _find_exit_blocks(self, cfg, body):
        """Find exit blocks"""
        exits = []
        for bid in body:
            block = cfg.blocks.get(bid)
            if not block:
                continue
            for succ in block.successors:
                if succ not in body:
                    exits.append(bid)
                    break
        return exits

    def _classify_loop(self, cfg, loop: Loop):
        """Classify loop type"""
        header_block = cfg.blocks.get(loop.header)
        if not header_block:
            return "unknown"

        # Count predecessors
        header_preds = header_block.predecessors
        external_preds = [p for p in header_preds if p not in loop.body]

        if not external_preds:
            return "infinite"  # No entry from outside loop

        # Check for latch (back edge source)
        has_cond = header_block.jump_type == "cond"

        if has_cond:
            # Check if condition is at the end (do-while) or start (while)
            latch = loop.body[-1] if loop.body else None
            if latch is not None:
                latch_block = cfg.blocks.get(latch)
                if latch_block and latch_block.jump_type == "cond":
                    return "do-while"
            return "while"

        return "for"

    def to_c(self, loop: Loop, cfg):
        """Convert loop to C"""
        lines = []
        if loop.loop_type == "while":
            lines.append(f"while (/* condition */) {{")
            lines.append(f"    // loop body: {len(loop.body)} blocks")
            lines.append("}")
        elif loop.loop_type == "do-while":
            lines.append("do {")
            lines.append(f"    // loop body: {len(loop.body)} blocks")
            lines.append("} while (/* condition */);")
        elif loop.loop_type == "for":
            lines.append("for (int i = 0; /* cond */; i++) {")
            lines.append(f"    // loop body: {len(loop.body)} blocks")
            lines.append("}")
        elif loop.loop_type == "infinite":
            lines.append("while (1) {")
            lines.append(f"    // infinite loop")
            lines.append("}")

        return "\n".join(lines)
