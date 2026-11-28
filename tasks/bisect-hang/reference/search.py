def _lower(xs, t):
    lo, hi = 0, len(xs)
    while lo < hi:
        mid = (lo + hi) // 2
        if xs[mid] < t:
            lo = mid + 1
        else:
            hi = mid
    return lo


def _upper(xs, t):
    lo, hi = 0, len(xs)
    while lo < hi:
        mid = (lo + hi) // 2
        if xs[mid] <= t:
            lo = mid + 1
        else:
            hi = mid
    return lo


def find_range(xs, target):
    a = _lower(xs, target)
    if a == len(xs) or xs[a] != target:
        return (-1, -1)
    return (a, _upper(xs, target) - 1)


def count_in_range(xs, lo, hi):
    if lo > hi:
        return 0
    return max(0, _upper(xs, hi) - _lower(xs, lo))
