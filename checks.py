from datetime import datetime, date

REQUIRED_FIELDS = ["vendor", "invoice_number", "invoice_date", "total"]


def to_num(value):
    """Turn a value into a number, or None if it is missing or not a number."""
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def parse_date(text):
    """Turn 'YYYY-MM-DD' text into a date, or None if it is invalid."""
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def check_invoice(inv, seen=None):
    """Return a list of problems. An empty list means no problems found."""
    seen = seen or set()
    problems = []

    # 1. Missing required fields
    for field in REQUIRED_FIELDS:
        if inv.get(field) in (None, "", []):
            problems.append(f"Missing required field: {field}")

    # 2. Line items and totals
    items = inv.get("line_items") or []
    total = to_num(inv.get("total"))
    tax = to_num(inv.get("tax")) or 0

    if not items:
        problems.append("No line items found")
    else:
        items_sum = 0
        for i, item in enumerate(items, start=1):
            qty = to_num(item.get("quantity"))
            price = to_num(item.get("unit_price"))
            amount = to_num(item.get("amount"))
            if amount is None:
                problems.append(f"Line {i}: amount is missing")
                continue
            items_sum += amount
            if qty is not None and price is not None:
                if abs(qty * price - amount) > 0.01:
                    problems.append(
                        f"Line {i}: {qty} x {price} = {qty * price:.2f}, "
                        f"but invoice says {amount:.2f}"
                    )
        if total is not None and abs(items_sum + tax - total) > 0.01:
            problems.append(
                f"Total mismatch: items {items_sum:.2f} + tax {tax:.2f} = "
                f"{items_sum + tax:.2f}, but invoice total is {total:.2f}"
            )

    # 3. Dates
    inv_date = parse_date(inv.get("invoice_date"))
    due_date = parse_date(inv.get("due_date"))
    if inv.get("invoice_date") and inv_date is None:
        problems.append("Invoice date is not a valid date")
    if inv_date and inv_date > date.today():
        problems.append("Invoice date is in the future")
    if inv_date and (date.today() - inv_date).days > 365:
        problems.append("Invoice is more than 1 year old")
    if inv_date and due_date and due_date < inv_date:
        problems.append("Due date is before invoice date")

    # 4. Duplicate (same vendor + same invoice number)
    key = (str(inv.get("vendor", "")).strip().lower(),
           str(inv.get("invoice_number", "")).strip().lower())
    if key in seen:
        problems.append("Possible DUPLICATE: this vendor and invoice number were seen before")

    return problems


def verdict(problems):
    if problems:
        return "NEEDS A HUMAN LOOK"
    return "SAFE TO APPROVE"