"""Stateful terminal scrollback with carriage return and history paging."""

from collections import deque

class Scrollback:
    def __init__(self, width, height, history=100):
        if width < 1 or height < 1:
            raise ValueError("Invalid terminal dimensions")
        self.width, self.height = width, height
        self.rows = deque([""], maxlen=height+history)
        self.column = 0
    def newline(self):
        self.rows.append("")
        self.column = 0
    def feed(self, chunk):
        for char in chunk:
            if char == "\n":
                self.newline()
            elif char == "\r":
                self.column = 0
            elif char >= " ":
                if self.column == self.width:
                    self.newline()
                line = self.rows.pop().ljust(self.column)
                self.rows.append(line[:self.column] + char + line[self.column+1:])
                self.column += 1
    def page(self, offset=0):
        rows = list(self.rows)
        stop = max(0, len(rows)-offset)
        return rows[max(0, stop-self.height):stop]

def analyze(data):
    terminal = Scrollback(data["width"], data["height"])
    for chunk in data["chunks"]:
        terminal.feed(chunk)
    return {"visible": terminal.page(), "history": list(terminal.rows)[:-data["height"]],
            "cursor_column": terminal.column}
