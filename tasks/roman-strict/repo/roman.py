def to_roman(n: int) -> str:
    """Integer 1..3999 -> canonical Roman numeral (uppercase, subtractive forms IV IX XL XC CD CM).
    Out of range -> ValueError; anything that is not an int (including bool) -> TypeError."""
    raise NotImplementedError


def from_roman(s: str) -> int:
    """Canonical Roman numeral -> integer. Only the exact string to_roman would produce is accepted
    (uppercase, no "IIII", "VX", "IC", "MMMM", ...); anything else raises ValueError."""
    raise NotImplementedError
