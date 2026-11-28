import pytest
from report import group

ROWS = [
    {"region": "eu", "shop": "x", "sales": 10, "user": "u1"},
    {"region": "eu", "shop": "x", "sales": None, "user": "u2"},
    {"region": "eu", "shop": "y", "sales": 4, "user": "u1"},
    {"region": "us", "shop": "x", "sales": 7, "user": "u3"},
    {"region": None, "shop": "x", "sales": 1},
    {"shop": "z"},
]

AGGS = {"n": ("count", "*"), "with_sales": ("count", "sales"), "total": ("sum", "sales"),
        "avg": ("mean", "sales"), "lo": ("min", "sales"), "hi": ("max", "sales"), "users": ("distinct", "user")}


def test_full():
    got = group(ROWS, ["region"], AGGS)
    assert got == [
        {"region": None, "n": 2, "with_sales": 1, "total": 1, "avg": 1.0, "lo": 1, "hi": 1, "users": 0},
        {"region": "eu", "n": 3, "with_sales": 2, "total": 14, "avg": 7.0, "lo": 4, "hi": 10, "users": 2},
        {"region": "us", "n": 1, "with_sales": 1, "total": 7, "avg": 7.0, "lo": 7, "hi": 7, "users": 1},
    ]
    assert list(got[0]) == ["region"] + list(AGGS)
    assert isinstance(got[1]["avg"], float)


def test_multi_key_sort_with_none():
    got = group(ROWS, ["shop", "region"], {"n": ("count", "*")})
    assert [(g["shop"], g["region"]) for g in got] == [("x", None), ("x", "eu"), ("x", "us"), ("y", "eu"), ("z", None)]


def test_empty_values():
    got = group([{"k": 1}, {"k": 1, "v": None}], ["k"], {"s": ("sum", "v"), "m": ("mean", "v"), "lo": ("min", "v"),
                                                         "hi": ("max", "v"), "c": ("count", "v"), "d": ("distinct", "v")})
    assert got == [{"k": 1, "s": 0, "m": None, "lo": None, "hi": None, "c": 0, "d": 0}]


def test_unknown_aggregator_before_rows():
    def rows():
        raise AssertionError("rows were consumed")
        yield
    with pytest.raises(ValueError):
        group(rows(), ["k"], {"x": ("median", "v")})


def test_no_rows():
    assert group([], ["k"], {"n": ("count", "*")}) == []
