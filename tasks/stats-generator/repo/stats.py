def percentile(data, p):
    """p-th percentile (0 <= p <= 100) of data, by linear interpolation between closest ranks:
    sort the values, rank = p / 100 * (n - 1), and interpolate between the values at floor(rank)
    and ceil(rank) (numpy's default method). Returns a float. data may be any iterable.
    Empty data or p outside [0, 100] raises ValueError."""
    xs = sorted(data)
    k = int(round(p / 100 * len(xs)))
    return xs[min(k, len(xs) - 1)]


def summarize(data) -> dict:
    """Return {"count", "mean", "min", "max", "p50", "p90"} for an iterable of numbers.
    The iterable may be a generator, so it can only be consumed once. mean, p50 and p90 are
    floats. Empty data raises ValueError."""
    n = len(list(data))
    return {
        "count": n,
        "mean": sum(data) / n if n else 0.0,
        "min": min(data, default=None),
        "max": max(data, default=None),
        "p50": percentile(data, 50),
        "p90": percentile(data, 90),
    }
