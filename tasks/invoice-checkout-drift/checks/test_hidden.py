import random
from decimal import Decimal

from checkout import cart_total
from invoice import invoice_lines, invoice_total
from pricing import line_total


def random_cart(rng):
    return [{"sku": f"S{j}", "price": f"{rng.randint(1, 99999) / 100:.2f}", "qty": rng.randint(1, 7),
             "discount": rng.choice([0, 5, 10, 12.5, 33]), "category": rng.choice(["standard", "food", "exempt"])}
            for j in range(rng.randint(1, 6))]


def test_lines_match_checkout():
    rng = random.Random(7)
    for _ in range(300):
        cart = random_cart(rng)
        lines = invoice_lines(cart)
        assert [l["total"] for l in lines] == [line_total(i) for i in cart]
        assert all(isinstance(l["total"], Decimal) for l in lines)
        assert invoice_total(cart) == cart_total(cart)


def test_known_case():
    cart = [{"sku": "X", "price": "19.99", "qty": 3, "discount": 10, "category": "standard"}]
    assert invoice_lines(cart)[0]["total"] == Decimal("58.43")
    assert invoice_lines(cart)[0]["sku"] == "X" and invoice_lines(cart)[0]["qty"] == 3


def test_empty():
    assert invoice_total([]) == cart_total([]) == Decimal("0")
