import math


def percentile(data, p):
    if not 0 <= p <= 100:
        raise ValueError("p must be in [0, 100]")
    xs = sorted(data)
    if not xs:
        raise ValueError("empty data")
    r = p / 100 * (len(xs) - 1)
    lo, hi = math.floor(r), math.ceil(r)
    return float(xs[lo] + (xs[hi] - xs[lo]) * (r - lo))


def summarize(data):
    xs = list(data)
    if not xs:
        raise ValueError("empty data")
    return {"count": len(xs), "mean": sum(xs) / len(xs), "min": min(xs), "max": max(xs),
            "p50": percentile(xs, 50), "p90": percentile(xs, 90)}
