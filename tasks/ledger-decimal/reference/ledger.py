from money import fmt, to_cents


class InsufficientFunds(Exception):
    pass


class Ledger:
    def __init__(self):
        self.accounts = {}

    def open(self, name, initial="0"):
        if name in self.accounts:
            raise ValueError(f"account exists: {name}")
        self.accounts[name] = to_cents(initial)

    def _positive(self, amount):
        c = to_cents(amount)
        if c <= 0:
            raise ValueError("amount must be positive")
        return c

    def deposit(self, name, amount):
        if name not in self.accounts:
            raise KeyError(name)
        self.accounts[name] += self._positive(amount)

    def transfer(self, src, dst, amount):
        for n in (src, dst):
            if n not in self.accounts:
                raise KeyError(n)
        c = self._positive(amount)
        if self.accounts[src] < c:
            raise InsufficientFunds(src)
        self.accounts[src] -= c
        self.accounts[dst] += c

    def balance(self, name) -> str:
        return fmt(self.accounts[name])
