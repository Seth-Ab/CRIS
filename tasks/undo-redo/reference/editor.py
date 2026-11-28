class Buffer:
    def __init__(self, text=""):
        self.text = text
        self._undo, self._redo = [], []
        self._typing_at = None

    def _apply(self, op, inverse=False):
        kind, pos, s = op
        if (kind == "ins") != inverse:
            self.text = self.text[:pos] + s + self.text[pos:]
        else:
            self.text = self.text[:pos] + self.text[pos + len(s):]

    def insert(self, pos, s):
        if not 0 <= pos <= len(self.text):
            raise IndexError(pos)
        if not s:
            return
        self._redo.clear()
        op = ("ins", pos, s)
        self._apply(op)
        if len(s) == 1 and self._typing_at == pos and self._undo:
            self._undo[-1].append(op)
        else:
            self._undo.append([op])
        self._typing_at = pos + 1 if len(s) == 1 else None

    def delete(self, pos, n):
        if n < 0 or pos < 0 or pos + n > len(self.text):
            raise IndexError((pos, n))
        self._typing_at = None
        if n == 0:
            return
        self._redo.clear()
        op = ("del", pos, self.text[pos:pos + n])
        self._apply(op)
        self._undo.append([op])

    def undo(self):
        self._typing_at = None
        if not self._undo:
            return False
        step = self._undo.pop()
        for op in reversed(step):
            self._apply(op, inverse=True)
        self._redo.append(step)
        return True

    def redo(self):
        self._typing_at = None
        if not self._redo:
            return False
        step = self._redo.pop()
        for op in step:
            self._apply(op)
        self._undo.append(step)
        return True
