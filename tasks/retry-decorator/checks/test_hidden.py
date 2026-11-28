import pytest
from retry import retry


def make(fails, exc=ValueError):
    calls = {"n": 0}
    def f(x, y=1):
        "doc"
        calls["n"] += 1
        if calls["n"] <= fails:
            raise exc("boom")
        return x + y
    return f, calls


def test_succeeds_after_failures_with_backoff():
    sleeps = []
    f, calls = make(2)
    g = retry(times=3, backoff=0.5, sleep=sleeps.append)(f)
    assert g(1, y=2) == 3 and calls["n"] == 3 and sleeps == [0.5, 1.0]


def test_reraises_last_and_no_final_sleep():
    sleeps = []
    f, calls = make(10)
    g = retry(times=3, backoff=1, sleep=sleeps.append)(f)
    with pytest.raises(ValueError):
        g(1)
    assert calls["n"] == 3 and sleeps == [1, 2]


def test_non_matching_exception_propagates():
    f, calls = make(1, KeyError)
    g = retry(times=5, exceptions=(ValueError,), sleep=lambda s: None)(f)
    with pytest.raises(KeyError):
        g(1)
    assert calls["n"] == 1


def test_zero_backoff_never_sleeps_and_metadata():
    def boom(s):
        raise AssertionError("slept")
    f, _ = make(1)
    g = retry(times=2, sleep=boom)(f)
    assert g(1) == 2 and g.__name__ == "f" and g.__doc__ == "doc"


def test_bad_times():
    with pytest.raises(ValueError):
        retry(times=0)
