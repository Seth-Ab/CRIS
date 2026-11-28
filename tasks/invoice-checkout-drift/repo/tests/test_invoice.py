from decimal import Decimal

from invoice import invoice_lines


def test_simple_line():
    lines = invoice_lines([{"sku": "A", "price": "10.00", "qty": 1, "category": "exempt"}])
    assert lines == [{"sku": "A", "qty": 1, "total": Decimal("10.00")}]
