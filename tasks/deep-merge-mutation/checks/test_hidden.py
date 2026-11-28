import copy
import settings
from settings import deep_merge


def test_no_mutation():
    a = {"x": {"y": 1, "l": [1]}, "k": 1}
    b = {"x": {"z": 2}, "k": 2}
    a0, b0 = copy.deepcopy(a), copy.deepcopy(b)
    out = deep_merge(a, b)
    assert a == a0 and b == b0
    assert out == {"x": {"y": 1, "l": [1], "z": 2}, "k": 2}


def test_result_does_not_alias_inputs():
    a = {"x": {"y": [1]}}
    out = deep_merge(a, {})
    out["x"]["y"].append(2)
    assert a == {"x": {"y": [1]}}


def test_lists_replace_and_dict_over_scalar():
    assert deep_merge({"l": [1, 2]}, {"l": [3]}) == {"l": [3]}
    assert deep_merge({"a": 1}, {"a": {"b": 2}}) == {"a": {"b": 2}}


def test_defaults_survive_load():
    before = copy.deepcopy(settings.DEFAULTS)
    settings.load({"db": {"port": 1, "opts": {"ssl": True}}, "tags": ["x"]})
    assert settings.DEFAULTS == before
