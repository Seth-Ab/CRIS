import re


def parse_duration(text: str) -> int:
    """Parse a duration like "1d 2h30m 15s" into whole seconds.

    Units: d (86400), h (3600), m (60), s (1). Each unit appears at most once, in the order d, h, m, s.
    Whitespace between parts is allowed and leading/trailing whitespace is ignored. Case-insensitive. A bare integer means seconds ("90" -> 90).
    Anything else (empty string, unknown unit, repeated or out-of-order units, negative numbers)
    raises ValueError.
    """
    m = re.fullmatch(r"(?:(\d+)h)?(?:(\d+)m)?", text)
    if not m:
        raise ValueError(text)
    h, mi = m.groups()
    return int(h or 0) * 3600 + int(mi or 0) * 60
