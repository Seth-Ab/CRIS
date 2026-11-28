from report import group


def test_sum():
    rows = [{"k": "a", "v": 1}, {"k": "a", "v": 2}, {"k": "b", "v": 5}]
    assert group(rows, ["k"], {"total": ("sum", "v")}) == [{"k": "a", "total": 3}, {"k": "b", "total": 5}]
