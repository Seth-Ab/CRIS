import random

from search import count_in_range, find_range


class CountingList(list):
    reads = 0

    def __getitem__(self, i):
        CountingList.reads += 1
        return super().__getitem__(i)

    def __iter__(self):
        CountingList.reads += len(self)
        return super().__iter__()


def brute_range(xs, t):
    idx = [i for i, x in enumerate(xs) if x == t]
    return (idx[0], idx[-1]) if idx else (-1, -1)


def test_random_against_brute_force():
    rng = random.Random(5)
    for _ in range(500):
        xs = sorted(rng.randint(0, 10) for _ in range(rng.randint(0, 15)))
        for t in range(-1, 12):
            assert find_range(xs, t) == brute_range(xs, t), (xs, t)
        for _ in range(5):
            lo, hi = rng.randint(-2, 12), rng.randint(-2, 12)
            assert count_in_range(xs, lo, hi) == sum(lo <= x <= hi for x in xs), (xs, lo, hi)


def test_known_hang_cases():
    assert find_range([1, 2, 2], 2) == (1, 2)
    assert find_range([2, 2], 2) == (0, 1)
    assert find_range([5, 5, 5, 5, 5], 5) == (0, 4)


def test_logarithmic():
    xs = CountingList(sorted(random.Random(2).randint(0, 1000) for _ in range(200_000)))
    CountingList.reads = 0
    for t in (0, 500, 999, 1001, -5):
        find_range(xs, t)
        count_in_range(xs, t - 100, t + 100)
    assert CountingList.reads < 1000, CountingList.reads
