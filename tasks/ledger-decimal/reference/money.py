from decimal import Decimal, InvalidOperation


def to_cents(amount) -> int:
    if isinstance(amount, (float, bool)):
        raise TypeError("float amounts are not allowed")
    try:
        d = amount if isinstance(amount, Decimal) else Decimal(str(amount))
    except InvalidOperation:
        raise ValueError(amount)
    if not d.is_finite():
        raise ValueError(amount)
    q = d * 100
    if q != q.to_integral_value():
        raise ValueError(amount)
    return int(q)


def fmt(cents: int) -> str:
    sign = "-" if cents < 0 else ""
    c = abs(cents)
    return f"{sign}${c // 100:,}.{c % 100:02d}"
