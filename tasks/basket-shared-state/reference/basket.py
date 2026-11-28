class Basket:
    __hash__ = None

    def __init__(self, owner, items=None):
        self.owner = owner
        self._q = {}
        for sku, qty in items or []:
            self.add(sku, qty)

    def add(self, sku, qty=1):
        if qty < 1:
            raise ValueError("qty must be >= 1")
        self._q[sku] = self._q.get(sku, 0) + qty

    def remove(self, sku, qty=1):
        if sku not in self._q:
            raise KeyError(sku)
        if qty > self._q[sku]:
            raise ValueError("not enough")
        self._q[sku] -= qty
        if self._q[sku] == 0:
            del self._q[sku]

    @property
    def items(self):
        return list(self._q.items())

    def merged(self, other):
        b = Basket(self.owner, self.items)
        for sku, qty in other.items:
            b.add(sku, qty)
        return b

    def __eq__(self, other):
        if not isinstance(other, Basket):
            return NotImplemented
        return self.owner == other.owner and self._q == other._q
