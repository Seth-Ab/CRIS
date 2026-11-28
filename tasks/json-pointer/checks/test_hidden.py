import copy

import pytest
from pointer import PointerError, get, parse, set_

DOC = {"a": {"b": [10, 20, {"c/d": 1, "e~f": 2}]}, "": 5, "0": "zero"}


@pytest.mark.parametrize("p,toks", [
    ("", []), ("/a/b", ["a", "b"]), ("/c~1d", ["c/d"]), ("/e~0f", ["e~f"]), ("/~01", ["~1"]),
    ("/", [""]), ("//x", ["", "x"]),
])
def test_parse(p, toks):
    assert parse(p) == toks


@pytest.mark.parametrize("p", ["a", "/~2", "/~", "x/y"])
def test_parse_errors(p):
    with pytest.raises(PointerError):
        parse(p)


def test_get():
    assert get(DOC, "/a/b/1") == 20
    assert get(DOC, "/a/b/2/c~1d") == 1
    assert get(DOC, "/a/b/2/e~0f") == 2
    assert get(DOC, "/") == 5
    assert get(DOC, "/0") == "zero"
    assert get(DOC, "") is DOC


@pytest.mark.parametrize("p", ["/a/b/3", "/a/b/01", "/a/b/-", "/a/x", "/a/b/-1", "/0/x", "/a/b/1/x", "/a/b/+1"])
def test_get_errors(p):
    with pytest.raises(PointerError):
        get(DOC, p)


def test_set_does_not_mutate():
    before = copy.deepcopy(DOC)
    new = set_(DOC, "/a/b/-", 30)
    assert new["a"]["b"] == [10, 20, {"c/d": 1, "e~f": 2}, 30]
    assert DOC == before
    new2 = set_(DOC, "/a/b/2/c~1d", 9)
    new2["a"]["b"][2]["e~f"] = 99
    assert DOC == before


def test_set_variants():
    assert set_(DOC, "/a/z", 1)["a"]["z"] == 1
    assert set_(DOC, "/a/b/0", 99)["a"]["b"][0] == 99
    assert set_(DOC, "", 7) == 7
    assert set_([1], "/0", 2) == [2]


@pytest.mark.parametrize("p", ["/missing/x", "/a/b/5", "/a/b/01", "/0/x"])
def test_set_errors(p):
    with pytest.raises(PointerError):
        set_(DOC, p, 1)
