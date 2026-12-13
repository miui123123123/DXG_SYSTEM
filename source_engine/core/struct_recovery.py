"""
Struct Recovery - Detect and recover struct types
"""
import re
from collections import defaultdict
from dataclasses import dataclass, field
from typing import Dict, List, Set


@dataclass
class StructField:
    offset: int
    size: int
    type_hint: str
    accesses: int = 0
    first_seen: int = 0
    guessed_name: str = ""


@dataclass
class StructInfo:
    name: str
    size: int
    fields: Dict[int, StructField] = field(default_factory=dict)
    base_regs: Set[str] = field(default_factory=set)
    access_count: int = 0


class StructRecovery:
    """Recover struct layouts from memory accesses"""

    SIZE_MAP = {
        "byte": 1,
        "word": 2,
        "dword": 4,
        "qword": 8,
    }
    TYPE_MAP = {
        1: "uint8_t",
        2: "uint16_t",
        4: "uint32_t",
        8: "uint64_t",
    }

    def __init__(self):
        self.structs = {}

    def recover(self, instructions):
        """Detect structs from [reg + offset] patterns"""
        # Group accesses by base register
        base_accesses = defaultdict(dict)  # reg → {offset: {size, count}}

        for idx, insn in enumerate(instructions):
            mnem = insn.get("mnem", "").lower()
            ops = insn.get("ops", "")

            # Match [reg+offset] or [reg-offset]
            for m in re.finditer(r"\[(\w+)\s*([+\-])\s*(0x[0-9a-fA-F]+|\d+)\]", ops):
                reg = m.group(1).lower()
                sign = m.group(2)
                offset_str = m.group(3)

                try:
                    offset = int(offset_str, 16) if "x" in offset_str.lower() else int(offset_str)
                except ValueError:
                    continue

                if sign == "-":
                    offset = -offset

                # Detect size
                size = 8
                for hint, sz in self.SIZE_MAP.items():
                    if hint in ops:
                        size = sz
                        break

                if offset not in base_accesses[reg]:
                    base_accesses[reg][offset] = {"size": size, "count": 0,
                                                    "first": idx}
                base_accesses[reg][offset]["count"] += 1
                base_accesses[reg][offset]["size"] = max(
                    base_accesses[reg][offset]["size"], size
                )

        # Build struct for each base register that has multiple accesses
        struct_idx = 0
        for reg, accesses in base_accesses.items():
            if len(accesses) < 2:
                continue

            struct_idx += 1
            struct = StructInfo(
                name=f"struct_{reg}_{struct_idx}",
                size=max(accesses.keys()) + 8,
                base_regs={reg},
            )

            for offset in sorted(accesses.keys()):
                info = accesses[offset]
                struct.fields[offset] = StructField(
                    offset=offset,
                    size=info["size"],
                    type_hint=self.TYPE_MAP.get(info["size"], "int"),
                    accesses=info["count"],
                    first_seen=info["first"],
                    guessed_name=self._guess_field_name(offset, info["size"]),
                )
                struct.access_count += info["count"]

            self.structs[struct.name] = struct

        return self.structs

    def _guess_field_name(self, offset, size):
        """Guess field name from offset"""
        if offset == 0:
            return "vtable"
        if size == 4 and offset % 4 == 0:
            return f"field_{offset:x}"
        if size == 8 and offset % 8 == 0:
            return f"ptr_{offset:x}"
        return f"field_{offset:x}"

    def to_c(self, struct_name=None):
        """Generate C struct definitions"""
        lines = []
        structs = [self.structs[struct_name]] if struct_name else list(self.structs.values())

        for struct in structs:
            lines.append(f"typedef struct {struct.name} {{")
            for offset in sorted(struct.fields.keys()):
                field = struct.fields[offset]
                lines.append(
                    f"    {field.type_hint:10s} {field.guessed_name};"
                    f"  // +0x{offset:x}, {field.accesses} accesses"
                )
            lines.append(f"}} {struct.name};  // size: 0x{struct.size:x}")
            lines.append("")

        return "\n".join(lines)

    def stats(self):
        return {
            "structs": len(self.structs),
            "total_fields": sum(len(s.fields) for s in self.structs.values()),
            "total_accesses": sum(s.access_count for s in self.structs.values()),
        }
