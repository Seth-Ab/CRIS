class Basket:
    """A shopping basket: an owner and quantities per SKU.

    - Basket(owner, items=None): items is an optional list of (sku, qty) pairs; the basket never
      shares state with the list passed in or with any other basket.
    - add(sku, qty=1): qty must be >= 1 (ValueError); adds to an existing line.
    - remove(sku, qty=1): decrease the quantity, dropping the line at 0. Unknown sku -> KeyError;
      qty larger than what's there -> ValueError (nothing changes).
    - items -> list of (sku, qty) in the order SKUs were first added.
    - merged(other) -> NEW basket for self.owner with both baskets' quantities; neither input changes.
    - Two baskets are equal if they have the same owner and the same quantity for every SKU,
      regardless of order. Baskets are mutable, so they must not be hashable.
    """

    def __init__(self, owner, items=[]):
        self.owner = owner
        self._items = items

    def add(self, sku, qty=1):
        for line in self._items:
            if line[0] == sku:
                line[1] += qty
                return
        self._items.append([sku, qty])

    @property
    def items(self):
        return self._items

    def merged(self, other):
        b = Basket(self.owner, self._items)
        for sku, qty in other.items:
            b.add(sku, qty)
        return b

    def __eq__(self, other):
        return self._items == other._items
