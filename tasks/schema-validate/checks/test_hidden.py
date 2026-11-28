from schema import validate

S = {
    "type": "object",
    "required": ["name", "age", "tags"],
    "additionalProperties": False,
    "properties": {
        "name": {"type": "string", "minLength": 2, "maxLength": 5},
        "age": {"type": "integer", "minimum": 0, "maximum": 150},
        "ratio": {"type": "number"},
        "role": {"enum": ["admin", "user"]},
        "tags": {"type": "array", "items": {"type": "string", "minLength": 1}},
        "meta": {"type": "object", "properties": {"ok": {"type": "boolean"}, "none": {"type": "null"}}},
    },
}


def test_valid():
    assert validate({"name": "bob", "age": 3, "tags": ["x"], "ratio": 1, "role": "user",
                     "meta": {"ok": True, "none": None}}, S) == []


def test_many_errors_sorted():
    got = validate({"name": "b", "age": -1, "tags": ["x", "", 3], "role": "root", "extra": 1, "zzz": 2}, S)
    assert got == sorted([
        "$.name: length must be >= 2",
        "$.age: must be >= 0",
        "$.tags[1]: length must be >= 1",
        "$.tags[2]: expected string",
        "$.role: must be one of ['admin', 'user']",
        "$: unexpected property 'extra'",
        "$: unexpected property 'zzz'",
    ])


def test_type_rules():
    assert validate(True, {"type": "integer"}) == ["$: expected integer"]
    assert validate(True, {"type": "number"}) == ["$: expected number"]
    assert validate(1.5, {"type": "integer"}) == ["$: expected integer"]
    assert validate(2, {"type": "number"}) == []
    assert validate(None, {"type": "null"}) == []
    assert validate([], {"type": "object"}) == ["$: expected object"]


def test_type_failure_stops_other_keywords():
    assert validate("x", {"type": "integer", "minimum": 5, "enum": [1]}) == ["$: expected integer"]
    assert validate({"age": "old"}, S) == sorted([
        "$: missing required property 'name'", "$: missing required property 'tags'", "$.age: expected integer"])


def test_inapplicable_keywords_ignored():
    assert validate("abc", {"minimum": 10, "items": {"type": "integer"}, "required": ["x"]}) == []
    assert validate(5, {"maxLength": 1}) == []
    assert validate([1, "a"], {"items": {"type": "integer", "maximum": 0}}) == sorted(
        ["$[0]: must be <= 0", "$[1]: expected integer"])


def test_nested():
    assert validate({"name": "ab", "age": 1, "tags": [], "meta": {"ok": 1, "none": 0}}, S) == sorted(
        ["$.meta.none: expected null", "$.meta.ok: expected boolean"])
