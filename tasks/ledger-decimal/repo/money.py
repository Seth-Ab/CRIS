def to_cents(amount) -> int:
    return int(amount * 100)


def fmt(cents: int) -> str:
    return f"${cents / 100:.2f}"
