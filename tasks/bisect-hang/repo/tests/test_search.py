from search import find_range


def test_single():
    assert find_range([1, 2, 3], 2) == (1, 1)
