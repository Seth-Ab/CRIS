import pytest
from cache import LRUCache


def test_basic_eviction():
    c = LRUCache(2)
    c.put("a", 1); c.put("b", 2); c.put("c", 3)
    assert c.get("a") is None and c.get("b") == 2 and c.get("c") == 3
    assert len(c) == 2


def test_get_refreshes_recency():
    c = LRUCache(2)
    c.put("a", 1); c.put("b", 2)
    c.get("a")
    c.put("c", 3)
    assert "a" in c and "b" not in c


def test_update_refreshes_and_keeps_size():
    c = LRUCache(2)
    c.put("a", 1); c.put("b", 2); c.put("a", 10); c.put("c", 3)
    assert c.get("a") == 10 and "b" not in c and len(c) == 2


def test_contains_does_not_refresh_and_keys_order():
    c = LRUCache(3)
    for k in "abc":
        c.put(k, k)
    assert "a" in c
    assert list(c.keys()) == ["a", "b", "c"]
    c.get("a")
    assert list(c.keys()) == ["b", "c", "a"]


def test_default_and_capacity():
    assert LRUCache(1).get("x", 5) == 5
    with pytest.raises(ValueError):
        LRUCache(0)
