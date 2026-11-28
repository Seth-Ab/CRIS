from decimal import Decimal

from checkout import cart_total
from pricing import line_total


def invoice_lines(items):
    return [{"sku": i["sku"], "qty": i["qty"], "total": line_total(i)} for i in items]


def invoice_total(items) -> Decimal:
    return cart_total(items)
