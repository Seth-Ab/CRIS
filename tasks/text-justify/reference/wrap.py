def justify(text, width):
    if width < 1:
        raise ValueError("width must be >= 1")
    words = text.split()
    for w in words:
        if len(w) > width:
            raise ValueError(f"word too long: {w}")
    lines, cur = [], []
    for w in words:
        if cur and len(" ".join(cur + [w])) > width:
            lines.append(cur)
            cur = []
        cur.append(w)
    if cur:
        lines.append(cur)
    out = []
    for i, ws in enumerate(lines):
        if i == len(lines) - 1 or len(ws) == 1:
            out.append(" ".join(ws).ljust(width))
            continue
        gaps = len(ws) - 1
        spaces = width - sum(map(len, ws))
        q, r = divmod(spaces, gaps)
        s = ""
        for j, w in enumerate(ws[:-1]):
            s += w + " " * (q + (1 if j < r else 0))
        out.append(s + ws[-1])
    return out
