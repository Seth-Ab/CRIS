import pytest
from durations import parse_duration


@pytest.mark.parametrize("src,exp", [
    ("1h30m", 5400), ("45m", 2700), ("1d", 86400), ("1d 2h30m 15s", 95415),
    ("90", 90), ("2H 5S", 7205), (" 10s ", 10), ("0s", 0),
])
def test_ok(src, exp):
    assert parse_duration(src) == exp


@pytest.mark.parametrize("src", ["", "   ", "5x", "1m1h", "1h1h", "-5s", "h", "1.5h"])
def test_bad(src):
    with pytest.raises(ValueError):
        parse_duration(src)
