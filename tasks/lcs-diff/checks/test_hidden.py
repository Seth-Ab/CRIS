import random

from textdiff import diff


def lcs_len(a, b):
    prev = [0] * (len(b) + 1)
    for x in a:
        cur = [0]
        for j, y in enumerate(b):
            cur.append(prev[j] + 1 if x == y else max(prev[j + 1], cur[j]))
        prev = cur
    return prev[-1]


def check(a, b):
    ops = diff(a, b)
    assert all(o in (" ", "-", "+") for o, _ in ops)
    assert [l for o, l in ops if o in " -"] == a
    assert [l for o, l in ops if o in " +"] == b
    assert sum(o == " " for o, _ in ops) == lcs_len(a, b)
    for (o1, _), (o2, _) in zip(ops, ops[1:]):
        assert not (o1 == "+" and o2 == "-"), ops


def test_exact():
    assert diff(["a", "b", "c"], ["a", "x", "c"]) == [(" ", "a"), ("-", "b"), ("+", "x"), (" ", "c")]
    assert diff([], ["x"]) == [("+", "x")]
    assert diff(["x"], []) == [("-", "x")]
    assert diff([], []) == []


def test_random_properties():
    rng = random.Random(3)
    for _ in range(400):
        a = [rng.choice("abc") for _ in range(rng.randint(0, 12))]
        b = [rng.choice("abc") for _ in range(rng.randint(0, 12))]
        check(a, b)


def test_large():
    rng = random.Random(1)
    a = [f"line {rng.randint(0, 300)}" for _ in range(1500)]
    b = list(a)
    for _ in range(150):
        b[rng.randrange(len(b))] = f"changed {rng.random()}"
    check(a, b)
