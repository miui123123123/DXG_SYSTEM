"""
Search Engine - Smart search across all data
"""
import re


class SearchEngine:
    def __init__(self):
        self.index = {
            "functions": [],
            "strings": [],
            "symbols": [],
            "classes": [],
            "regions": [],
            "dlls": [],
        }

    def index_functions(self, functions):
        self.index["functions"] = functions or []

    def index_strings(self, strings):
        self.index["strings"] = strings or []

    def index_symbols(self, symbols):
        self.index["symbols"] = symbols or []

    def index_classes(self, classes):
        self.index["classes"] = classes or []

    def index_regions(self, regions):
        self.index["regions"] = regions or []

    def index_dlls(self, dlls):
        self.index["dlls"] = dlls or []

    def search(self, query, category=None, limit=100):
        """Search across all categories"""
        q = query.lower().strip()
        if not q:
            return []

        results = []

        # Choose categories
        cats = [category] if category else self.index.keys()

        for cat in cats:
            items = self.index.get(cat, [])
            for item in items:
                score = self._score(item, q, cat)
                if score > 0:
                    results.append({
                        "category": cat,
                        "score": score,
                        "item": item,
                    })

        # Sort by score
        results.sort(key=lambda x: -x["score"])
        return results[:limit]

    def _score(self, item, query, category):
        """Score an item for match quality"""
        if isinstance(item, dict):
            # Search in common keys
            for key in ["name", "addr", "string", "str", "path", "class_name"]:
                val = item.get(key)
                if val is None:
                    continue
                sval = str(val).lower()
                if query in sval:
                    # Exact match = higher score
                    if sval == query:
                        return 100
                    if sval.startswith(query):
                        return 80
                    return 50
        elif isinstance(item, str):
            if query in item.lower():
                return 40
        return 0

    def search_by_address(self, addr_str):
        """Find everything at an address"""
        try:
            if addr_str.startswith("0x"):
                addr = int(addr_str, 16)
            else:
                addr = int(addr_str)
        except ValueError:
            return []
        return self.search(hex(addr), limit=50)

    def stats(self):
        return {k: len(v) for k, v in self.index.items()}
