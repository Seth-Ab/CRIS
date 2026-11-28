def format_size(n: int, binary: bool = False, precision: int = 1) -> str:
    """Human-readable size for a byte count.

    - SI units (base 1000): B, kB, MB, GB, TB, PB. binary=True (base 1024): B, KiB, MiB, GiB, TiB, PiB.
    - Below one kilo-unit: "<n> B" with no decimals ("999 B", "0 B").
    - Otherwise pick the largest unit where the value is >= 1, round it to `precision` decimals
      using round-half-up on the exact decimal value (so 1.225 -> "1.23" with precision 2), and drop
      trailing zeros and a trailing "." ("1.5 kB", "2 MB").
    - If rounding reaches the next unit (999.95 kB -> 1000.0), use the next unit instead ("1 MB").
    - Values beyond PB stay in PB. Negative n keeps its sign ("-1.5 kB").
    """
    raise NotImplementedError


def parse_size(s: str) -> int:
    """Parse "1.5 KiB", "2.5kb", "10 B", "7" (bytes) etc. into a byte count.

    - A non-negative decimal number, optional whitespace, then an optional unit; surrounding
      whitespace is ignored. Units are case-insensitive: b; k/kb, m/mb, g/gb, t/tb, p/pb (powers
      of 1000); ki/kib, mi/mib, gi/gib, ti/tib, pi/pib (powers of 1024).
    - The result is rounded to the nearest integer (halves round up).
    - Anything else raises ValueError.
    """
    raise NotImplementedError
