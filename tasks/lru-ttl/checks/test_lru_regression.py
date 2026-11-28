import pytest
from cache import LRUCache


def test_basic_eviction():
    c = LRUCache(2)
    c.put("a", 1); c.put("b", 2); c.put("c", 3)
    assert c.get("a") is None and c.get("b") == 2 and c.get("c") == 3 and len(c) == 2


def test_get_refreshes_recency():
    c = LRUCache(2)
    c.put("a", 1); c.put("b", 2); c.get("a"); c.put("c", 3)
    assert "a" in c and "b" not in c


def test_keys_order_and_capacity():
    c = LRUCache(3)
    for k in "abc":
        c.put(k, k)
    assert "a" in c and list(c.keys()) == ["a", "b", "c"]
    c.get("a")
    assert list(c.keys()) == ["b", "c", "a"]
    with pytest.raises(ValueError):
        LRUCache(0)
