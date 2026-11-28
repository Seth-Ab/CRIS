from decimal import Decimal

import pytest
from ledger import InsufficientFunds, Ledger
from money import fmt, to_cents


def test_cents_exact():
    assert to_cents("0.29") == 29
    assert to_cents("19.99") == 1999
    assert to_cents(Decimal("1.1")) == 110
    assert to_cents(5) == 500
    assert to_cents("-3.10") == -310


def test_reject():
    for bad in ["1.234", "abc", ""]:
        with pytest.raises(ValueError):
            to_cents(bad)
    with pytest.raises(TypeError):
        to_cents(0.1)


def test_fmt():
    assert fmt(123456) == "$1,234.56"
    assert fmt(-500) == "-$5.00"
    assert fmt(7) == "$0.07"
    assert fmt(123456789) == "$1,234,567.89"


def test_flow():
    l = Ledger()
    l.open("a", "10.00")
    l.open("b")
    l.deposit("a", "0.29")
    l.transfer("a", "b", "5.15")
    assert l.balance("a") == "$5.14" and l.balance("b") == "$5.15"


def test_errors_leave_state_unchanged():
    l = Ledger()
    l.open("a", "1.00")
    l.open("b")
    with pytest.raises(InsufficientFunds):
        l.transfer("a", "b", "2.00")
    for bad in ["0", "-1.00"]:
        with pytest.raises(ValueError):
            l.deposit("a", bad)
        with pytest.raises(ValueError):
            l.transfer("a", "b", bad)
    with pytest.raises(KeyError):
        l.deposit("zz", "1")
    with pytest.raises(KeyError):
        l.transfer("a", "zz", "0.50")
    with pytest.raises(TypeError):
        l.deposit("a", 1.5)
    assert l.balance("a") == "$1.00" and l.balance("b") == "$0.00"
    with pytest.raises(ValueError):
        l.open("a")
