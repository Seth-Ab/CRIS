from decimal import ROUND_HALF_UP, Decimal

TAX_RATES = {"standard": Decimal("0.0825"), "food": Decimal("0.02"), "exempt": Decimal("0")}


def money(x) -> Decimal:
    return Decimal(x).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def line_total(item) -> Decimal:
    """price * qty, minus the line discount (percent 0-100), plus tax for the category on the
    discounted amount, rounded to cents once at the end."""
    gross = Decimal(item["price"]) * item["qty"]
    net = gross * (1 - Decimal(item.get("discount", 0)) / 100)
    return money(net * (1 + TAX_RATES[item.get("category", "standard")]))
