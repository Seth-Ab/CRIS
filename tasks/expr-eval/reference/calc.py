import re

_TOK = re.compile(r"\s*(?:(\d+\.\d*|\.\d+|\d+)|(\*\*|//|[-+*/%()]))")


def _tokenize(s):
    toks, pos = [], 0
    s = s.rstrip()
    while pos < len(s):
        m = _TOK.match(s, pos)
        if not m:
            raise ValueError(f"bad input at {pos}")
        num, op = m.groups()
        toks.append(("num", float(num) if "." in num else int(num)) if num else ("op", op))
        pos = m.end()
    return toks


def evaluate(expr):
    toks = _tokenize(expr)
    i = 0

    def peek():
        return toks[i] if i < len(toks) else (None, None)

    def take(op=None):
        nonlocal i
        t = peek()
        if t[0] is None or (op and t != ("op", op)):
            raise ValueError("unexpected end" if t[0] is None else f"unexpected {t[1]}")
        i += 1
        return t

    def expr_():
        v = term()
        while peek() in (("op", "+"), ("op", "-")):
            op = take()[1]
            r = term()
            v = v + r if op == "+" else v - r
        return v

    def term():
        v = factor()
        while peek() in (("op", "*"), ("op", "/"), ("op", "//"), ("op", "%")):
            op = take()[1]
            r = factor()
            if op == "*":
                v = v * r
            elif op == "/":
                v = v / r
            elif op == "//":
                v = v // r
            else:
                v = v % r
        return v

    def factor():
        if peek() in (("op", "+"), ("op", "-")):
            op = take()[1]
            v = factor()
            return v if op == "+" else -v
        return power()

    def power():
        base = atom()
        if peek() == ("op", "**"):
            take()
            return base ** factor()
        return base

    def atom():
        t = take()
        if t[0] == "num":
            return t[1]
        if t == ("op", "("):
            v = expr_()
            take(")")
            return v
        raise ValueError(f"unexpected {t[1]}")

    v = expr_()
    if i != len(toks):
        raise ValueError(f"unexpected {toks[i][1]}")
    return v
