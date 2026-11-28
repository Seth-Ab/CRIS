import pytest
from pager import page_count, paginate


@pytest.mark.parametrize("n,per,exp", [(0, 3, 0), (1, 3, 1), (3, 3, 1), (4, 3, 2), (10, 3, 4), (9, 3, 3)])
def test_page_count(n, per, exp):
    assert page_count(n, per) == exp


def test_pages_cover_everything():
    items = list(range(10))
    pages = [paginate(items, p, 3) for p in range(1, page_count(10, 3) + 1)]
    assert sum(pages, []) == items
    assert pages[-1] == [9]


def test_past_end_and_errors():
    assert paginate([1, 2], 5, 2) == []
    with pytest.raises(ValueError):
        paginate([1], 0, 1)
    with pytest.raises(ValueError):
        page_count(1, 0)
