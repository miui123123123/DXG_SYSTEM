"""
Navigator - Navigation history and bookmarks (IDA-style)
"""


class Navigator:
    def __init__(self):
        self.history = []
        self.position = -1
        self.bookmarks = {}  # name -> addr
        self.recent = []

    def visit(self, addr, name="", kind="function"):
        """Visit a location"""
        entry = {"addr": addr, "name": name, "kind": kind}
        # Don't duplicate consecutive
        if self.history and self.history[-1]["addr"] == addr:
            return
        # Truncate forward history
        self.history = self.history[:self.position + 1]
        self.history.append(entry)
        self.position = len(self.history) - 1
        self.recent.append(entry)
        if len(self.recent) > 100:
            self.recent = self.recent[-50:]

    def back(self):
        if self.position > 0:
            self.position -= 1
            return self.history[self.position]
        return None

    def forward(self):
        if self.position < len(self.history) - 1:
            self.position += 1
            return self.history[self.position]
        return None

    def current(self):
        if 0 <= self.position < len(self.history):
            return self.history[self.position]
        return None

    def add_bookmark(self, name, addr):
        self.bookmarks[name] = addr

    def remove_bookmark(self, name):
        self.bookmarks.pop(name, None)

    def get_bookmark(self, name):
        return self.bookmarks.get(name)

    def list_bookmarks(self):
        return self.bookmarks.copy()

    def list_recent(self, n=20):
        return self.recent[-n:]
