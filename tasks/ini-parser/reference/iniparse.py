import re


class ParseError(ValueError):
    def __init__(self, lineno, msg):
        super().__init__(f"line {lineno}: {msg}")
        self.lineno = lineno


_REF = re.compile(r"%(%|\((\w+)\)s)?")


def parse(text):
    raw = {"DEFAULT": {}}
    cur, last_key = "DEFAULT", None
    for n, line in enumerate(text.splitlines(), 1):
        s = line.strip()
        if not s or s[0] in ";#":
            continue
        if line[0].isspace():
            if last_key is None:
                raise ParseError(n, "continuation without a key")
            v, ln = raw[cur][last_key]
            raw[cur][last_key] = (v + "\n" + s, ln)
            continue
        if s.startswith("["):
            if not s.endswith("]"):
                raise ParseError(n, "unterminated section header")
            cur = s[1:-1].strip()
            raw.setdefault(cur, {})
            last_key = None
            continue
        m = re.search(r"[=:]", s)
        if not m:
            raise ParseError(n, "expected key = value")
        k, v = s[: m.start()].strip().lower(), s[m.end():].strip()
        if not k:
            raise ParseError(n, "empty key")
        raw[cur][k] = (v, n)
        last_key = k

    def interp(merged, key, depth):
        value, ln = merged[key]
        if depth > 10:
            raise ParseError(ln, "interpolation too deep")

        def rep(m):
            if m.group(1) is None:
                raise ParseError(ln, "bare %")
            if m.group(1) == "%":
                return "%"
            name = m.group(2).lower()
            if name not in merged:
                raise ParseError(ln, f"missing key {name}")
            return interp(merged, name, depth + 1)

        return _REF.sub(rep, value)

    out = {}
    for sec, items in raw.items():
        if sec == "DEFAULT" and not items:
            continue
        merged = {**raw["DEFAULT"], **items}
        out[sec] = {k: interp(merged, k, 0) for k in merged}
    return out
