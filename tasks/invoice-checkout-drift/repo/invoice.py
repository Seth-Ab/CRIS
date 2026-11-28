from decimal import Decimal

from pricing import TAX_RATES


def invoice_lines(items):
    lines = []
    for i in items:
        gross = Decimal(i["price"]) * i["qty"]
        tax = gross * TAX_RATES[i.get("category", "standard")]
        disc = gross * Decimal(i.get("discount", 0)) / 100
        lines.append({"sku": i["sku"], "qty": i["qty"], "total": round(gross + tax - disc, 2)})
    return lines


def invoice_total(items):
    return sum(l["total"] for l in invoice_lines(items))
