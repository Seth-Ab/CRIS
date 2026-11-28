import re
from decimal import ROUND_HALF_UP, Decimal

_SI = ["B", "kB", "MB", "GB", "TB", "PB"]
_IEC = ["B", "KiB", "MiB", "GiB", "TiB", "PiB"]


def format_size(n, binary=False, precision=1):
    base, units = (1024, _IEC) if binary else (1000, _SI)
    sign, n = ("-" if n < 0 else ""), abs(n)
    if n < base:
        return f"{sign}{n} B"
    v, i = Decimal(n), 0
    while v >= base and i < len(units) - 1:
        v /= base
        i += 1
    q = Decimal(1).scaleb(-precision)
    r = v.quantize(q, rounding=ROUND_HALF_UP)
    if r >= base and i < len(units) - 1:
        i += 1
        r = (r / base).quantize(q, rounding=ROUND_HALF_UP)
    s = f"{r:f}"
    if "." in s:
        s = s.rstrip("0").rstrip(".")
    return f"{sign}{s} {units[i]}"


_UNITS = {"": 1, "b": 1}
for _k, _p in zip("kmgtp", range(1, 6)):
    _UNITS[_k] = _UNITS[_k + "b"] = 1000 ** _p
    _UNITS[_k + "i"] = _UNITS[_k + "ib"] = 1024 ** _p


def parse_size(s):
    m = re.fullmatch(r"\s*(\d+(?:\.\d+)?|\.\d+)\s*([A-Za-z]*)\s*", s)
    if not m or m.group(2).lower() not in _UNITS:
        raise ValueError(f"bad size: {s!r}")
    v = Decimal(m.group(1)) * _UNITS[m.group(2).lower()]
    return int(v.quantize(Decimal(1), rounding=ROUND_HALF_UP))
