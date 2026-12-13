"""
Tree View - Hierarchical display
"""
from rich.tree import Tree
from rich.text import Text
from .theme import style


class TreeView:
    def __init__(self, title="Tree"):
        self.title = title
        self.tree = Tree(f"[{style('title')}]{title}[/]")

    def add_module(self, name, addr, size=0):
        node = self.tree.add(
            f"[{style('symbol')}]📦 {name}[/] "
            f"[{style('addr')}]@ {hex(addr) if isinstance(addr, int) else addr}[/] "
            f"[{style('number')}]({size:,} bytes)[/]"
        )
        return node

    def add_function(self, parent, name, addr, extra=""):
        text = f"[{style('symbol')}]{name}[/] [{style('addr')}]@ {addr}[/]"
        if extra:
            text += f" [{style('comment')}]{extra}[/]"
        return parent.add(text)

    def add_class(self, name, addr, methods=None):
        node = self.tree.add(
            f"[{style('keyword')}]🏛️ {name}[/] [{style('addr')}]@ {addr}[/]"
        )
        if methods:
            for m in methods[:20]:
                node.add(f"[{style('symbol')}]→ {m}[/]")
        return node

    def add_region(self, base, size, perms, path):
        return self.tree.add(
            f"[{style('addr')}]{hex(base)}[/]-"
            f"[{style('addr')}]{hex(base+size)}[/] "
            f"[{style('info')}][{perms}][/] "
            f"[{style('comment')}]{path[:60]}[/]"
        )

    def build_from_functions(self, functions):
        """Group functions by module/source"""
        groups = {}
        for f in functions:
            src = f.get("source", "unknown")
            groups.setdefault(src, []).append(f)
        for src, funcs in groups.items():
            node = self.add_module(src, 0, len(funcs))
            for f in funcs[:50]:
                self.add_function(node, f.get("name", "?"),
                                  f.get("addr", "?"),
                                  f.get("type", ""))
        return self.tree

    def build_from_classes(self, classes):
        for c in classes[:100]:
            self.add_class(c.get("name", "?"), c.get("addr", "?"))
        return self.tree

    def get(self):
        return self.tree
