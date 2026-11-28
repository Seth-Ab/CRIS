import inspect
import itertools
import re

import kmerge
from kmerge import merge


class Counting:
    def __init__(self, it):
        self.it, self.pulled = iter(it), 0

    def __iter__(self):
        return self

    def __next__(self):
        v = next(self.it)
        self.pulled += 1
        return v


def test_basic_and_ties():
    assert list(merge([1, 4, 7], [2, 5], [3, 6, 8, 9])) == list(range(1, 10))
    got = list(merge([(1, "a"), (3, "a")], [(1, "b"), (2, "b")], key=lambda x: x[0]))
    assert got == [(1, "a"), (1, "b"), (2, "b"), (3, "a")]
    assert list(merge([1, 1], [1], key=None)) == [1, 1, 1]
    assert list(merge()) == [] and list(merge([], [1], [])) == [1]


def test_reverse_and_unique():
    assert list(merge([5, 3, 1], [4, 2], reverse=True)) == [5, 4, 3, 2, 1]
    assert list(merge([1, 1, 2], [1, 3], unique=True)) == [1, 2, 3]
    assert list(merge(["a", "B"], ["A", "b"], key=str.lower, unique=True)) == ["a", "B"]
    assert list(merge([3, 3, 1], [3, 2], reverse=True, unique=True)) == [3, 2, 1]


def test_unorderable_items_with_key():
    a = [{"t": 1}, {"t": 3}]
    b = [{"t": 1}, {"t": 2}]
    assert [d["t"] for d in merge(a, b, key=lambda d: d["t"])] == [1, 1, 2, 3]


def test_lazy_infinite():
    assert list(itertools.islice(merge(itertools.count(0, 2), itertools.count(1, 2)), 6)) == [0, 1, 2, 3, 4, 5]
    srcs = [Counting(itertools.count(i, 3)) for i in range(3)]
    m = merge(*srcs)
    assert sum(s.pulled for s in srcs) == 0
    first5 = list(itertools.islice(m, 5))
    assert first5 == [0, 1, 2, 3, 4]
    assert sum(s.pulled for s in srcs) <= 5 + 3


def test_no_heapq_merge():
    src = inspect.getsource(kmerge)
    assert "heapq.merge" not in src and not re.search(r"from\s+heapq\s+import[^\n]*\bmerge\b", src)
