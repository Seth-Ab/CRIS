from decimal import Decimal

from pricing import line_total, money


def cart_total(items) -> Decimal:
    return money(sum((line_total(i) for i in items), Decimal(0)))
