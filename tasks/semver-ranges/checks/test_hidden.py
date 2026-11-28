import pytest
from semver import Version, satisfies

ORDER = ["1.0.0-alpha", "1.0.0-alpha.1", "1.0.0-alpha.beta", "1.0.0-beta", "1.0.0-beta.2",
         "1.0.0-beta.11", "1.0.0-rc.1", "1.0.0", "1.0.1", "1.1.0", "2.0.0"]


def test_precedence():
    vs = [Version.parse(s) for s in ORDER]
    for a, b in zip(vs, vs[1:]):
        assert a < b and b > a and a != b and a <= b
    assert sorted(reversed(vs)) == vs


def test_parse_fields_and_str():
    v = Version.parse("1.2.3-rc.10+build.001")
    assert (v.major, v.minor, v.patch) == (1, 2, 3)
    assert v.prerelease == ("rc", 10) and v.build == ("build", "001")
    assert str(v) == "1.2.3-rc.10+build.001"
    assert Version.parse("1.2.3+a") == Version.parse("1.2.3+b")
    assert Version.parse("1.0.0-0a") < Version.parse("1.0.0")


@pytest.mark.parametrize("s", ["1.2", "01.2.3", "1.02.3", "1.2.3-01", "1.2.3-", "v1.2.3", "1.2.3+",
                               "1.2.3-a..b", " 1.2.3", "1.2.3-a_b", "1.2.3.4", "a.b.c"])
def test_invalid(s):
    with pytest.raises(ValueError):
        Version.parse(s)


@pytest.mark.parametrize("v,spec,ok", [
    ("1.2.3", "1.2.3", True), ("1.2.3", "=1.2.3", True), ("1.2.4", ">1.2.3", True),
    ("1.2.3", ">=1.2.3 <2.0.0", True), ("2.0.0", ">=1.2.3 <2.0.0", False),
    ("1.9.9", "^1.2.3", True), ("2.0.0", "^1.2.3", False), ("1.2.2", "^1.2.3", False),
    ("0.2.9", "^0.2.3", True), ("0.3.0", "^0.2.3", False),
    ("0.0.3", "^0.0.3", True), ("0.0.4", "^0.0.3", False),
    ("1.2.9", "~1.2.3", True), ("1.3.0", "~1.2.3", False),
    ("1.2.3-beta.2", ">=1.2.3-beta.1", True), ("1.2.4-beta.2", ">=1.2.3-beta.1", False),
    ("1.2.3-beta.2", "^1.2.3-alpha", True), ("1.3.0-beta", "^1.2.3", False),
    ("1.2.3+build", "1.2.3", True), ("1.0.0", "<=1.0.0", True), ("1.0.0", "<1.0.0", False),
])
def test_satisfies(v, spec, ok):
    assert satisfies(v, spec) is ok


def test_bad_spec():
    with pytest.raises(ValueError):
        satisfies("1.0.0", ">>1.0.0")
