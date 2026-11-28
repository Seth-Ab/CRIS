def diff(a, b):
    n, m = len(a), len(b)
    L = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        Li, Li1, ai = L[i], L[i + 1], a[i]
        for j in range(m - 1, -1, -1):
            Li[j] = Li1[j + 1] + 1 if ai == b[j] else (Li1[j] if Li1[j] >= Li[j + 1] else Li[j + 1])
    ops, i, j = [], 0, 0
    while i < n or j < m:
        if i < n and j < m and a[i] == b[j]:
            ops.append((" ", a[i])); i += 1; j += 1
        elif j >= m or (i < n and L[i + 1][j] >= L[i][j + 1]):
            ops.append(("-", a[i])); i += 1
        else:
            ops.append(("+", b[j])); j += 1
    out, run = [], []

    def flush():
        out.extend([o for o in run if o[0] == "-"] + [o for o in run if o[0] == "+"])
        run.clear()

    for op in ops:
        if op[0] == " ":
            flush()
            out.append(op)
        else:
            run.append(op)
    flush()
    return out
