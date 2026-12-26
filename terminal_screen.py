class Screen:

    def __init__(self, width=20, height=5):
        if width < 1 or height < 1:
            raise ValueError('Positive size required')
        self.w = width
        self.h = height
        self.lines = [[' '] * width for _ in range(height)]
        self.x = self.y = 0

    def newline(self):
        self.x = 0
        self.y += 1
        if self.y == self.h:
            self.lines.pop(0)
            self.lines.append([' '] * self.w)
            self.y -= 1

    def write(self, text):
        for ch in text:
            if ch == '\n':
                self.newline()
            elif ch == '\r':
                self.x = 0
            elif ch == '\x08':
                self.x = max(0, self.x - 1)
            else:
                if self.x == self.w:
                    self.newline()
                self.lines[self.y][self.x] = ch
                self.x += 1

    def render(self):
        return '\n'.join((''.join(line) for line in self.lines))
if __name__ == '__main__':
    s = Screen()
    s.write('hello\rHELLO\nterminal buffer')
    print(s.render())
