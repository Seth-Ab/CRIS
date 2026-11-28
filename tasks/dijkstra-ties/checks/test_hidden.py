import itertools
import random

import pytest
from routes import shortest_path


def brute(edges, s, g):
    adj = {}
    for u, v, w in edges:
        for a, b in ((u, v), (v, u)):
            adj.setdefault(a, {})
            adj[a][b] = min(w, adj[a].get(b, float("inf")))
    if s == g:
        return (0, [s])
    best = None

    def dfs(node, path, cost):
        nonlocal best
        if node == g:
            cand = (cost, path)
            if best is None or cand < best:
                best = (cost, list(path))
            return
        for nb, w in adj.get(node, {}).items():
            if nb not in path:
                dfs(nb, path + [nb], cost + w)

    dfs(s, [s], 0)
    return best


def test_simple():
    e = [("a", "b", 1), ("b", "c", 2), ("a", "c", 5)]
    assert shortest_path(e, "a", "c") == (3, ["a", "b", "c"])
    assert shortest_path(e, "c", "a") == (3, ["c", "b", "a"])


def test_ties_lexicographic():
    e = [("s", "b", 1), ("b", "t", 1), ("s", "a", 1), ("a", "t", 1), ("s", "t", 2)]
    assert shortest_path(e, "s", "t") == (2, ["s", "a", "t"])


def test_parallel_and_unreachable_and_self():
    e = [("a", "b", 5), ("b", "a", 2), ("c", "d", 1)]
    assert shortest_path(e, "a", "b") == (2, ["a", "b"])
    assert shortest_path(e, "a", "d") is None
    assert shortest_path(e, "zz", "zz") == (0, ["zz"])
    assert shortest_path(e, "zz", "a") is None


def test_negative():
    with pytest.raises(ValueError):
        shortest_path([("a", "b", 1), ("x", "y", -1)], "a", "b")


def test_random_against_brute_force():
    rng = random.Random(11)
    nodes = list("abcdefg")
    for _ in range(300):
        edges = [(u, v, rng.randint(1, 4)) for u, v in itertools.combinations(nodes, 2) if rng.random() < 0.35]
        s, g = rng.choice(nodes), rng.choice(nodes)
        assert shortest_path(edges, s, g) == brute(edges, s, g), (edges, s, g)


def test_float_weights():
    assert shortest_path([("a", "b", 0.5), ("b", "c", 0.25)], "a", "c") == (0.75, ["a", "b", "c"])
