from cache import LRUCache


class Clock:
    def __init__(self):
        self.t = 0.0

    def __call__(self):
        return self.t


def test_expiry_boundary():
    clk = Clock()
    c = LRUCache(4, ttl=10, clock=clk)
    c.put("a", 1)
    clk.t = 9.99
    assert c.get("a") == 1
    clk.t = 10
    assert c.get("a") is None and "a" not in c and len(c) == 0 and list(c.keys()) == []


def test_per_entry_and_default_none():
    clk = Clock()
    c = LRUCache(4, clock=clk)
    c.put("forever", 1)
    c.put("short", 2, ttl=1)
    clk.t = 1000
    assert c.get("forever") == 1 and c.get("short", "gone") == "gone"


def test_get_does_not_extend_but_put_resets():
    clk = Clock()
    c = LRUCache(4, ttl=5, clock=clk)
    c.put("a", 1)
    c.put("b", 1)
    clk.t = 4
    assert c.get("a") == 1
    c.put("b", 2)
    clk.t = 5
    assert "a" not in c and c.get("b") == 2
    clk.t = 9
    assert "b" not in c


def test_expired_do_not_cause_eviction():
    clk = Clock()
    c = LRUCache(2, clock=clk)
    c.put("a", 1, ttl=1)
    c.put("b", 2)
    clk.t = 2
    c.put("c", 3)
    assert c.get("b") == 2 and c.get("c") == 3 and len(c) == 2


def test_lru_still_applies_to_live_entries():
    clk = Clock()
    c = LRUCache(2, ttl=100, clock=clk)
    c.put("a", 1); c.put("b", 2); c.get("a"); c.put("c", 3)
    assert "b" not in c and list(c.keys()) == ["a", "c"]


def test_purge_and_len():
    clk = Clock()
    c = LRUCache(5, clock=clk)
    c.put("a", 1, ttl=1); c.put("b", 1, ttl=1); c.put("c", 1)
    clk.t = 1
    assert c.purge() == 2 and c.purge() == 0
    assert len(c) == 1 and list(c.keys()) == ["c"]
