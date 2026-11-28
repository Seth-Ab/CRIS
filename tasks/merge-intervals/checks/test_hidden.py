import pytest
from intervals import merge_intervals, total_covered


def test_merge():
    assert merge_intervals([(5, 6), (1, 3), (2, 4)]) == [(1, 4), (5, 6)]
    assert merge_intervals([(1, 2), (2, 3)]) == [(1, 3)]
    assert merge_intervals([(1, 10), (2, 3)]) == [(1, 10)]
    assert merge_intervals([]) == []
    assert merge_intervals([(3, 3)]) == [(3, 3)]


def test_no_mutation_and_errors():
    src = [(3, 4), (1, 2)]
    merge_intervals(src)
    assert src == [(3, 4), (1, 2)]
    with pytest.raises(ValueError):
        merge_intervals([(2, 1)])


def test_total():
    assert total_covered([(1, 3), (2, 5), (10, 11)]) == 5
    assert total_covered([]) == 0
