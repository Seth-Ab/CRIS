def find_range(xs, target):
    """Return (first, last) indices of target in the sorted list xs, or (-1, -1) if absent."""
    lo, hi = 0, len(xs) - 1
    first = -1
    while lo <= hi:
        mid = (lo + hi) // 2
        if xs[mid] < target:
            lo = mid + 1
        elif xs[mid] > target:
            hi = mid - 1
        else:
            first = mid
            hi = mid - 1
    if first == -1:
        return (-1, -1)
    lo, hi = first, len(xs) - 1
    while lo < hi:
        mid = (lo + hi) // 2
        if xs[mid] <= target:
            lo = mid
        else:
            hi = mid - 1
    return (first, lo)


def count_in_range(xs, lo, hi):
    """Number of elements x in the sorted list xs with lo <= x <= hi."""
    a, _ = find_range(xs, lo)
    _, b = find_range(xs, hi)
    if a == -1 or b == -1:
        return 0
    return b - a + 1
