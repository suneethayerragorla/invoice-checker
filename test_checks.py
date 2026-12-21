
from checks import check_invoice, verdict

# Test 1: Clean invoice
clean_invoice = {
    "vendor": "ABC Supplies Ltd",
    "invoice_number": "INV-1001",
    "invoice_date": "2026-12-01",
    "due_date": "2026-12-31",
    "subtotal": 100,
    "tax": 10,
    "total": 110,
    "line_items": [
        {
            "description": "Office supplies",
            "quantity": 2,
            "unit_price": 50,
            "amount": 100
        }
    ]
}

# Test 2: Duplicate of an approved invoice
duplicate_invoice = clean_invoice.copy()

# Test 3: Wrong total
wrong_invoice = clean_invoice.copy()
wrong_invoice["total"] = 150

approved_records = {
    ("abcsuppliesltd", "inv-1001")
}

tests = [
    ("Clean invoice", clean_invoice, set()),
    ("Duplicate invoice", duplicate_invoice, approved_records),
    ("Wrong total", wrong_invoice, set())
]

for name, invoice, seen in tests:
    problems = check_invoice(invoice, seen)

    print("\n", name)
    print("Verdict:", verdict(problems))
    print("Problems:", problems)
