import time

import pytest
from pq import TaskQueue


def test_order_and_fifo():
    q = TaskQueue()
    for t, p in [("a", 2), ("b", 1), ("c", 2), ("d", 1)]:
        q.push(t, p)
    assert len(q) == 4 and "a" in q
    assert [q.pop() for _ in range(4)] == ["b", "d", "a", "c"]
    with pytest.raises(KeyError):
        q.pop()
    with pytest.raises(KeyError):
        q.peek()


def test_update_priority_and_reinsert_order():
    q = TaskQueue()
    q.push("a", 5); q.push("b", 3); q.push("c", 3)
    q.push("a", 1)
    assert q.peek() == "a" and len(q) == 3
    q.push("b", 3)
    assert [q.pop() for _ in range(3)] == ["a", "c", "b"]


def test_remove():
    q = TaskQueue()
    q.push("a", 1); q.push("b", 2)
    q.remove("a")
    assert "a" not in q and len(q) == 1 and q.pop() == "b"
    with pytest.raises(KeyError):
        q.remove("zz")
    q.push("x", 1); q.remove("x"); q.push("x", 2)
    assert q.pop() == "x" and len(q) == 0


def test_performance():
    q = TaskQueue()
    t0 = time.perf_counter()
    for i in range(20000):
        q.push(i, (i * 7919) % 1000)
    for i in range(0, 20000, 3):
        q.push(i, 0)
    out = [q.pop() for _ in range(20000)]
    assert time.perf_counter() - t0 < 1.5
    assert out[:5] == [1000, 2000, 4000, 5000, 7000] and len(q) == 0
