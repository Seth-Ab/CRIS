import re


def _seg_regex(seg):
    out, i, n = [], 0, len(seg)
    while i < n:
        c = seg[i]
        if c == "\\" and i + 1 < n:
            out.append(re.escape(seg[i + 1]))
            i += 2
        elif c == "*":
            while i < n and seg[i] == "*":
                i += 1
            out.append("[^/]*")
        elif c == "?":
            out.append("[^/]")
            i += 1
        elif c == "[":
            neg = i + 1 < n and seg[i + 1] == "!"
            j = seg.find("]", i + 1 + neg + 1)
            if j < 0:
                out.append(re.escape("["))
                i += 1
                continue
            body = "".join("-" if ch == "-" else re.escape(ch) for ch in seg[i + 1 + neg:j])
            out.append(f"[^/{body}]" if neg else f"(?:(?!/)[{body}])")
            i = j + 1
        else:
            out.append(re.escape(c))
            i += 1
    return "".join(out)


def _match(ps, xs):
    if not ps:
        return not xs
    if ps[0] == "**":
        if len(ps) == 1:
            return len(xs) >= 1
        return any(_match(ps[1:], xs[k:]) for k in range(len(xs) + 1))
    if not xs:
        return False
    return re.fullmatch(_seg_regex(ps[0]), xs[0]) is not None and _match(ps[1:], xs[1:])


def match(pattern, path):
    return _match(pattern.split("/"), path.split("/"))
