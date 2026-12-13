"""
CFG Recovery - Control Flow Graph Reconstruction
يبني رسم بياني للتحكم من assembly
"""
from collections import defaultdict
from dataclasses import dataclass, field
from typing import List, Set, Dict, Optional
import re


@dataclass
class BasicBlock:
    """Basic block in CFG"""
    id: int
    start_addr: int
    end_addr: int
    instructions: List[str] = field(default_factory=list)
    successors: List[int] = field(default_factory=list)
    predecessors: List[int] = field(default_factory=list)
    is_entry: bool = False
    is_exit: bool = False
    jump_type: str = ""  # cond, uncond, call, ret


@dataclass
class CFG:
    """Control Flow Graph"""
    entry: Optional[int] = None
    blocks: Dict[int, BasicBlock] = field(default_factory=dict)
    exit_blocks: List[int] = field(default_factory=list)

    def add_block(self, block: BasicBlock):
        self.blocks[block.id] = block

    def connect(self, from_id: int, to_id: int):
        if from_id in self.blocks and to_id in self.blocks:
            if to_id not in self.blocks[from_id].successors:
                self.blocks[from_id].successors.append(to_id)
            if from_id not in self.blocks[to_id].predecessors:
                self.blocks[to_id].predecessors.append(from_id)


class CFGRecovery:
    """Recover CFG from assembly"""

    JUMPS_UNCOND = {"jmp"}
    JUMPS_COND = {"je", "jne", "jz", "jnz", "jg", "jge", "jl", "jle",
                  "ja", "jae", "jb", "jbe", "js", "jns", "jo", "jno",
                  "jp", "jnp", "jcxz", "jecxz", "jrcxz"}
    CALLS = {"call"}
    RETURNS = {"ret", "retn", "leave"}

    def __init__(self):
        self.insn_re = re.compile(
            r"^(0x[0-9a-fA-F]+):\s+(\S+)\s*(.*)$"
        )

    def parse_asm(self, asm_lines):
        """Parse asm lines to structured format"""
        instructions = []
        for line in asm_lines:
            m = self.insn_re.match(line.strip())
            if not m:
                # Try alternative format
                m2 = re.match(r"^([0-9a-fA-F]+):\s+(\S+)\s*(.*)$", line.strip())
                if m2:
                    addr_str = m2.group(1)
                    addr = int(addr_str, 16)
                    instructions.append({
                        "addr": addr,
                        "mnem": m2.group(2).lower(),
                        "ops": m2.group(3).strip(),
                        "raw": line,
                    })
                continue
            addr = int(m.group(1), 16)
            instructions.append({
                "addr": addr,
                "mnem": m.group(2).lower(),
                "ops": m.group(3).strip(),
                "raw": line,
            })
        return instructions

    def build_cfg(self, asm_lines, function_start=0):
        """Build a CFG from assembly"""
        instructions = self.parse_asm(asm_lines)
        if not instructions:
            return CFG()

        cfg = CFG()
        blocks = []
        current_block_insns = []
        current_block_id = 0

        # First pass: identify block boundaries
        leaders = set()
        leaders.add(instructions[0]["addr"])
        addresses = {i["addr"]: idx for idx, i in enumerate(instructions)}

        for i, insn in enumerate(instructions):
            mnem = insn["mnem"]

            # Next instruction after jump/call/ret is a leader
            if mnem in self.JUMPS_COND or mnem in self.JUMPS_UNCOND or mnem in self.RETURNS:
                if i + 1 < len(instructions):
                    leaders.add(instructions[i + 1]["addr"])

            # Jump target is a leader
            if mnem in self.JUMPS_COND or mnem in self.JUMPS_UNCOND:
                target = self._parse_target(insn["ops"])
                if target is not None:
                    leaders.add(target)

        # Second pass: build blocks
        current_block_insns = []
        current_block_start = None

        for i, insn in enumerate(instructions):
            if insn["addr"] in leaders:
                # Close previous block
                if current_block_insns:
                    self._finalize_block(cfg, current_block_insns)

                current_block_insns = [insn]
                current_block_start = insn["addr"]
            else:
                current_block_insns.append(insn)

        # Finalize last block
        if current_block_insns:
            self._finalize_block(cfg, current_block_insns)

        # Connect blocks
        self._connect_blocks(cfg)

        # Set entry
        if instructions:
            cfg.entry = cfg.blocks[0].id if 0 in cfg.blocks else None

        return cfg

    def _finalize_block(self, cfg: CFG, instructions):
        """Finalize a block"""
        if not instructions:
            return
        block_id = len(cfg.blocks)
        block = BasicBlock(
            id=block_id,
            start_addr=instructions[0]["addr"],
            end_addr=instructions[-1]["addr"],
            instructions=[i["raw"] for i in instructions],
            is_entry=(block_id == 0),
        )

        last = instructions[-1]
        mnem = last["mnem"]
        if mnem in self.JUMPS_UNCOND:
            block.jump_type = "uncond"
        elif mnem in self.JUMPS_COND:
            block.jump_type = "cond"
        elif mnem in self.CALLS:
            block.jump_type = "call"
        elif mnem in self.RETURNS:
            block.jump_type = "ret"
            block.is_exit = True

        cfg.add_block(block)
        if block.is_exit:
            cfg.exit_blocks.append(block_id)

    def _connect_blocks(self, cfg: CFG):
        """Connect blocks via jumps"""
        # Map address → block_id
        addr_to_block = {}
        for bid, block in cfg.blocks.items():
            addr_to_block[block.start_addr] = bid
            addr_to_block[block.end_addr] = bid

        for bid, block in cfg.blocks.items():
            if not block.instructions:
                continue
            last = block.instructions[-1]
            m = self.insn_re.match(last.strip())
            if not m:
                continue
            mnem = m.group(2).lower()
            ops = m.group(3).strip()

            if mnem in self.JUMPS_UNCOND:
                target = self._parse_target(ops)
                if target is not None and target in addr_to_block:
                    cfg.connect(bid, addr_to_block[target])
            elif mnem in self.JUMPS_COND:
                # Conditional: two successors (fallthrough + jump)
                # Fallthrough
                next_block = self._find_next_block(cfg, bid)
                if next_block is not None:
                    cfg.connect(bid, next_block)
                # Jump target
                target = self._parse_target(ops)
                if target is not None and target in addr_to_block:
                    cfg.connect(bid, addr_to_block[target])
            elif mnem not in self.RETURNS:
                # Fallthrough to next block
                next_block = self._find_next_block(cfg, bid)
                if next_block is not None:
                    cfg.connect(bid, next_block)

    def _find_next_block(self, cfg: CFG, current_id: int):
        """Find block after current"""
        ids = sorted(cfg.blocks.keys())
        try:
            idx = ids.index(current_id)
            if idx + 1 < len(ids):
                return ids[idx + 1]
        except ValueError:
            pass
        return None

    def _parse_target(self, ops):
        """Parse jump target from operands"""
        ops = ops.strip()
        m = re.match(r"0x([0-9a-fA-F]+)", ops)
        if m:
            return int(m.group(1), 16)
        m = re.match(r"([0-9a-fA-F]+)h?", ops)
        if m:
            try:
                return int(m.group(1), 16)
            except ValueError:
                return None
        return None

    def to_dot(self, cfg: CFG, title="CFG"):
        """Export CFG as Graphviz DOT"""
        lines = [f"digraph {title} {{", '  rankdir=TB;',
                 '  node [shape=box, style=rounded, fontname="Consolas"];']
        for bid, block in cfg.blocks.items():
            label = f"BB{bid}\\n0x{block.start_addr:x}\\n"
            insns = "\\l".join(
                i.split(":")[-1].strip()[:30]
                for i in block.instructions[:5]
            )
            label += insns + "\\l"
            color = "lightblue"
            if block.is_entry: color = "lightgreen"
            elif block.is_exit: color = "lightyellow"
            lines.append(f'  B{bid} [label="{label}", fillcolor="{color}"];')
            for succ in block.successors:
                lines.append(f"  B{bid} -> B{succ};")
        lines.append("}")
        return "\n".join(lines)

    def stats(self, cfg: CFG):
        return {
            "blocks": len(cfg.blocks),
            "edges": sum(len(b.successors) for b in cfg.blocks.values()),
            "exit_blocks": len(cfg.exit_blocks),
            "entry": cfg.entry,
        }
