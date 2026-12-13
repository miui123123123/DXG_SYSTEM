"""AOB Signature Matcher"""


class SignatureMatcher:
    def parse(self, pattern_str):
        out = []
        for p in pattern_str.strip().split():
            out.append(None if p in ("??", "?", "**") else int(p, 16))
        return out

    def find(self, data, pattern):
        hits = []
        plen = len(pattern)
        for i in range(len(data) - plen + 1):
            for j, b in enumerate(pattern):
                if b is not None and data[i + j] != b:
                    break
            else:
                hits.append(i)
        return hits

    def scan(self, scanner, pattern_str, max_per_region=500):
        pat = self.parse(pattern_str)
        results = []
        for r in scanner.list_regions(max_size=32 * 1024 * 1024):
            data = scanner.read(r["start"], r["size"])
            if len(data) < len(pat):
                continue
            for off in self.find(data, pat)[:max_per_region]:
                results.append({"addr": r["start"] + off, "region": r["path"]})
        return results
