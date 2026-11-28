from ledger import Ledger


def test_open_and_deposit():
    l = Ledger()
    l.open("a", "1.00")
    l.deposit("a", "2.50")
    assert l.balance("a") == "$3.50"
