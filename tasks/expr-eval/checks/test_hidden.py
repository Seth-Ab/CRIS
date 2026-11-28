import pytest
from calc import evaluate

CASES = ["1+2*3-4/2", "7//2", "-7//2", "-7%3", "2**-1", "-2**2", "(-2)**2", "2**3**2", "--3", "-+-3",
         ".5+1", "5.+1", "2*(3+4)**2", "10/4", "2**-2**2", "3 - -3", "1.5*2", " ( 1 + 2 ) * 3 ",
         "100", "2*-3", "-(2+3)*-(1)", "7%-3", "2**0.5", "((((1))))", "4/2", "-3**-1"]


@pytest.mark.parametrize("e", CASES)
def test_matches_python(e):
    expected = eval(e)
    got = evaluate(e)
    assert got == pytest.approx(expected)
    assert type(got) is type(expected)


@pytest.mark.parametrize("e", ["", "1+", "(1", "1)", "2 3", "1..2", "abc", "2**", "*2", "()", "1 + * 2", "3(4)", "1e5"])
def test_malformed(e):
    with pytest.raises(ValueError):
        evaluate(e)


@pytest.mark.parametrize("e", ["1/0", "5//0", "1 % 0", "2/(1-1)"])
def test_zero_division(e):
    with pytest.raises(ZeroDivisionError):
        evaluate(e)
