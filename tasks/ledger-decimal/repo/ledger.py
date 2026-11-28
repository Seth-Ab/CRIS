from money import fmt, to_cents


class InsufficientFunds(Exception):
    pass


class Ledger:
    def __init__(self):
        self.accounts = {}

    def open(self, name, initial="0"):
        if name in self.accounts:
            raise ValueError(f"account exists: {name}")
        self.accounts[name] = to_cents(float(initial))

    def deposit(self, name, amount):
        self.accounts[name] += to_cents(float(amount))

    def transfer(self, src, dst, amount):
        c = to_cents(float(amount))
        if self.accounts[src] < c:
            raise InsufficientFunds(src)
        self.accounts[src] -= c
        self.accounts[dst] += c

    def balance(self, name) -> str:
        return fmt(self.accounts[name])
