import pytest
from deps import CycleError, build_order


def test_basic():
    assert build_order({"app": ["lib", "util"], "lib": ["util"], "util": []}) == ["util", "lib", "app"]


def test_tie_break_is_global_not_dfs():
    assert build_order({"c": [], "b": [], "a": ["c"]}) == ["b", "c", "a"]
    assert build_order({"z": ["y"], "y": [], "a": ["z"], "m": []}) == ["m", "y", "z", "a"]


def test_implicit_and_dupes_and_empty():
    assert build_order({"x": ["y", "z"]}) == ["y", "z", "x"]
    assert build_order({"a": ["b", "b"]}) == ["b", "a"]
    assert build_order({}) == []


def test_cycle():
    with pytest.raises(CycleError) as e:
        build_order({"c": ["a"], "a": ["b"], "b": ["c"], "d": []})
    assert e.value.cycle == ["a", "b", "c", "a"]


def test_cycle_behind_tail():
    with pytest.raises(CycleError) as e:
        build_order({"z": ["m"], "m": ["q"], "q": ["m"]})
    assert e.value.cycle == ["m", "q", "m"]


def test_self_cycle():
    with pytest.raises(CycleError) as e:
        build_order({"a": ["a"], "b": []})
    assert e.value.cycle == ["a", "a"]


def test_large_chain_is_fast():
    n = 3000
    deps = {f"p{i:05d}": [f"p{i + 1:05d}"] for i in range(n)}
    order = build_order(deps)
    assert order[0] == f"p{n:05d}" and order[-1] == "p00000"
