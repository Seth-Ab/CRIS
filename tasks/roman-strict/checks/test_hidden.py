import pytest
from roman import from_roman, to_roman


def test_known():
    assert [to_roman(n) for n in (1, 4, 9, 14, 40, 90, 400, 1994, 2024, 3999)] == [
        "I", "IV", "IX", "XIV", "XL", "XC", "CD", "MCMXCIV", "MMXXIV", "MMMCMXCIX"]


def test_round_trip():
    for n in range(1, 4000):
        assert from_roman(to_roman(n)) == n


@pytest.mark.parametrize("s", ["", "IIII", "VX", "IC", "XM", "MMMM", "iv", "IIV", "VV", "LL", "DD", "IXI",
                               "XCX", "CMC", "IVI", "XXXX", "CCCC", "VIIII", "IL", "ID", "XD", "MCMC", "A", " I", "I "])
def test_invalid(s):
    with pytest.raises(ValueError):
        from_roman(s)


def test_to_roman_errors():
    for n in (0, -1, 4000):
        with pytest.raises(ValueError):
            to_roman(n)
    for n in (True, 1.0, "5"):
        with pytest.raises(TypeError):
            to_roman(n)
