import math
import random

import pytest
from stats import percentile, summarize


def ref_pct(xs, p):
    xs = sorted(xs)
    r = p / 100 * (len(xs) - 1)
    lo, hi = math.floor(r), math.ceil(r)
    return xs[lo] + (xs[hi] - xs[lo]) * (r - lo)


def test_percentile_known():
    assert percentile([1, 2, 3, 4], 50) == pytest.approx(2.5)
    assert percentile([10], 90) == pytest.approx(10.0)
    assert percentile([3, 1, 2], 0) == pytest.approx(1.0)
    assert percentile([3, 1, 2], 100) == pytest.approx(3.0)
    assert percentile(iter([1, 2, 3, 4, 5]), 90) == pytest.approx(4.6)
    assert isinstance(percentile([1, 2], 50), float)


def test_percentile_random():
    rng = random.Random(8)
    for _ in range(200):
        xs = [rng.uniform(-100, 100) for _ in range(rng.randint(1, 30))]
        p = rng.choice([0, 1, 25, 33.3, 50, 75, 90, 99, 100])
        assert percentile(xs, p) == pytest.approx(ref_pct(xs, p))


def test_errors():
    for bad in ([], iter([])):
        with pytest.raises(ValueError):
            percentile(bad, 50)
    with pytest.raises(ValueError):
        percentile([1], 101)
    with pytest.raises(ValueError):
        percentile([1], -1)
    with pytest.raises(ValueError):
        summarize(x for x in [])


def test_summarize_generator():
    s = summarize(x * x for x in range(1, 11))
    vals = [x * x for x in range(1, 11)]
    assert s["count"] == 10 and s["min"] == 1 and s["max"] == 100
    assert s["mean"] == pytest.approx(38.5) and isinstance(s["mean"], float)
    assert s["p50"] == pytest.approx(ref_pct(vals, 50)) and s["p90"] == pytest.approx(ref_pct(vals, 90))


def test_summarize_list_and_single():
    assert summarize([5])["p90"] == pytest.approx(5.0)
    assert summarize([2, 4])["mean"] == pytest.approx(3.0)
