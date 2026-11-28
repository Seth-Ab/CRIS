import pytest
from ratelimit import TokenBucket


class Clock:
    def __init__(self):
        self.t = 100.0

    def __call__(self):
        return self.t


def test_starts_full_and_consumes():
    c = Clock()
    b = TokenBucket(3, 1, clock=c)
    assert [b.allow() for _ in range(4)] == [True, True, True, False]


def test_fractional_refill():
    c = Clock()
    b = TokenBucket(2, 0.5, clock=c)
    assert b.allow(2)
    c.t += 1
    assert not b.allow()
    assert b.tokens() == pytest.approx(0.5)
    c.t += 1
    assert b.allow()


def test_cap_and_all_or_nothing():
    c = Clock()
    b = TokenBucket(5, 1, clock=c)
    c.t += 1000
    assert b.tokens() == pytest.approx(5)
    assert b.allow(3)
    assert not b.allow(3)
    assert b.tokens() == pytest.approx(2)


def test_wait_time():
    c = Clock()
    b = TokenBucket(4, 2, clock=c)
    assert b.wait_time(4) == 0.0
    assert b.allow(4)
    assert b.wait_time(3) == pytest.approx(1.5)
    assert b.tokens() == pytest.approx(0)
    c.t += 1.5
    assert b.wait_time(3) == pytest.approx(0.0)
    assert b.allow(3)


def test_validation():
    c = Clock()
    b = TokenBucket(4, 1, clock=c)
    for n in (0, 5, -1):
        with pytest.raises(ValueError):
            b.allow(n)
        with pytest.raises(ValueError):
            b.wait_time(n)
    for cap, rate in ((0, 1), (1, 0), (-1, 1)):
        with pytest.raises(ValueError):
            TokenBucket(cap, rate, clock=c)


def test_clock_backwards():
    c = Clock()
    b = TokenBucket(2, 1, clock=c)
    b.allow(2)
    c.t -= 50
    assert b.tokens() == pytest.approx(0)
    assert not b.allow()
