from fractions import Fraction


class Matrix:
    def __init__(self, rows):
        if not rows or not all(isinstance(r, list) and r for r in rows) or len({len(r) for r in rows}) != 1:
            raise ValueError("rows must be a non-empty rectangular list of lists")
        self._r = [list(r) for r in rows]

    @classmethod
    def identity(cls, n):
        return cls([[1 if i == j else 0 for j in range(n)] for i in range(n)])

    @property
    def shape(self):
        return (len(self._r), len(self._r[0]))

    @property
    def rows(self):
        return [list(r) for r in self._r]

    @property
    def T(self):
        return Matrix([list(c) for c in zip(*self._r)])

    def __matmul__(self, o):
        if self.shape[1] != o.shape[0]:
            raise ValueError("shape mismatch")
        cols = list(zip(*o._r))
        return Matrix([[sum(a * b for a, b in zip(r, c)) for c in cols] for r in self._r])

    def __eq__(self, o):
        return isinstance(o, Matrix) and self._r == o._r

    def _square(self):
        if self.shape[0] != self.shape[1]:
            raise ValueError("not square")

    def det(self):
        self._square()
        a = [[Fraction(x) for x in r] for r in self._r]
        n, d = len(a), Fraction(1)
        for c in range(n):
            p = next((r for r in range(c, n) if a[r][c] != 0), None)
            if p is None:
                return 0
            if p != c:
                a[c], a[p] = a[p], a[c]
                d = -d
            d *= a[c][c]
            for r in range(c + 1, n):
                f = a[r][c] / a[c][c]
                a[r] = [x - f * y for x, y in zip(a[r], a[c])]
        return d.numerator if d.denominator == 1 else d

    def inverse(self):
        self._square()
        n = self.shape[0]
        a = [[Fraction(x) for x in r] + [Fraction(int(i == j)) for j in range(n)] for i, r in enumerate(self._r)]
        for c in range(n):
            p = next((r for r in range(c, n) if a[r][c] != 0), None)
            if p is None:
                raise ValueError("singular")
            a[c], a[p] = a[p], a[c]
            pv = a[c][c]
            a[c] = [x / pv for x in a[c]]
            for r in range(n):
                if r != c and a[r][c] != 0:
                    f = a[r][c]
                    a[r] = [x - f * y for x, y in zip(a[r], a[c])]
        return Matrix([r[n:] for r in a])
