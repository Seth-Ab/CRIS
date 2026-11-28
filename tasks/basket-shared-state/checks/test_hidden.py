import pytest
from basket import Basket


def test_no_shared_default():
    a, b = Basket("ann"), Basket("bob")
    a.add("apple")
    assert b.items == [] and a.items == [("apple", 1)]


def test_input_list_not_shared():
    src = [("x", 2)]
    a = Basket("ann", src)
    a.add("x", 3)
    a.add("y")
    assert src == [("x", 2)]
    assert a.items == [("x", 5), ("y", 1)]
    lst = a.items
    lst.append(("z", 1))
    assert a.items == [("x", 5), ("y", 1)]


def test_merged_leaves_inputs():
    a, b = Basket("ann", [("x", 1)]), Basket("bob", [("x", 2), ("y", 1)])
    m = a.merged(b)
    assert m.owner == "ann" and m.items == [("x", 3), ("y", 1)]
    assert a.items == [("x", 1)] and b.items == [("x", 2), ("y", 1)]


def test_remove():
    a = Basket("ann", [("x", 3)])
    a.remove("x", 2)
    assert a.items == [("x", 1)]
    with pytest.raises(ValueError):
        a.remove("x", 2)
    assert a.items == [("x", 1)]
    a.remove("x")
    assert a.items == []
    with pytest.raises(KeyError):
        a.remove("x")
    with pytest.raises(ValueError):
        a.add("y", 0)


def test_equality_and_unhashable():
    assert Basket("a", [("x", 1), ("y", 2)]) == Basket("a", [("y", 2), ("x", 1)])
    assert Basket("a", [("x", 1)]) != Basket("b", [("x", 1)])
    assert Basket("a", [("x", 1)]) != Basket("a", [("x", 2)])
    assert Basket("a") != "a"
    with pytest.raises(TypeError):
        hash(Basket("a"))
