
from datetime import date, datetime

REQUIRED_FIELDS = [
    "vendor",
    "invoice_number",
    "invoice_date",
    "total",
]

DUPLICATE_PROBLEM = (
    "Possible DUPLICATE: this vendor and invoice number were seen before"
)


def invoice_key(vendor, number):
    """Create a standard key for comparing vendor and invoice number."""
    return tuple(
        "".join(str(value or "").casefold().split())
        for value in (vendor, number)
    )


def to_num(value):
    """Convert a value into a number safely."""
    if value is None or value == "":
        return None

    try:
        number = float(value)
        if number != number or number in (float("inf"), float("-inf")):
            return None
        return number
    except (TypeError, ValueError):
        return None


def parse_date(value):
    """Convert YYYY-MM-DD into a date."""
    try:
        return datetime.strptime(str(value), "%Y-%m-%d").date()
    except (TypeError, ValueError):
        return None


def check_invoice(inv, seen=None):
    """Check invoice details and return all detected problems."""

    seen = seen or set()
    problems = []

    # 1. Required fields
    for field in REQUIRED_FIELDS:
        if inv.get(field) in (None, "", []):
            problems.append(f"Missing required field: {field}")

    # 2. Validate numeric total
    total = to_num(inv.get("total"))

    if inv.get("total") not in (None, "") and total is None:
        problems.append("Invoice total is not a valid number")

    # 3. Validate tax
    tax = to_num(inv.get("tax"))

    if inv.get("tax") not in (None, "") and tax is None:
        problems.append("Tax is not a valid number")

    if tax is not None and tax < 0:
        problems.append("Tax cannot be negative")

    # 4. Validate line items
    items = inv.get("line_items") or []
    items_sum = 0

    if not isinstance(items, list) or not items:
        problems.append("No line items found")
        items = []

    for i, item in enumerate(items, start=1):

        if not isinstance(item, dict):
            problems.append(f"Line {i}: invalid line item")
            continue

        qty = to_num(item.get("quantity"))
        price = to_num(item.get("unit_price"))
        amount = to_num(item.get("amount"))

        if qty is None:
            problems.append(f"Line {i}: quantity is missing or invalid")

        if price is None:
            problems.append(f"Line {i}: unit price is missing or invalid")

        if amount is None:
            problems.append(f"Line {i}: amount is missing or invalid")
            continue

        if qty is not None and qty <= 0:
            problems.append(f"Line {i}: quantity must be greater than zero")

        if price is not None and price < 0:
            problems.append(f"Line {i}: unit price cannot be negative")

        if amount < 0:
            problems.append(f"Line {i}: amount cannot be negative")

        items_sum += amount

        if qty is not None and price is not None:
            expected = qty * price

            if abs(expected - amount) > 0.01:
                problems.append(
                    f"Line {i}: {qty} x {price} = {expected:.2f}, "
                    f"but invoice says {amount:.2f}"
                )

    # 5. Check subtotal against line items
    subtotal = to_num(inv.get("subtotal"))

    if inv.get("subtotal") not in (None, "") and subtotal is None:
        problems.append("Subtotal is not a valid number")

    if subtotal is not None:
        if abs(items_sum - subtotal) > 0.01:
            problems.append(
                f"Subtotal mismatch: line items total {items_sum:.2f}, "
                f"but invoice says {subtotal:.2f}"
            )

    # 6. Check subtotal + tax = total
    if subtotal is not None and total is not None and tax is not None:
        expected_total = subtotal + tax

        if abs(expected_total - total) > 0.01:
            problems.append(
                f"Total mismatch: subtotal {subtotal:.2f} + "
                f"tax {tax:.2f} = {expected_total:.2f}, "
                f"but invoice total is {total:.2f}"
            )

    elif subtotal is None and total is not None and tax is not None:
        expected_total = items_sum + tax

        if abs(expected_total - total) > 0.01:
            problems.append(
                f"Total mismatch: line items {items_sum:.2f} + "
                f"tax {tax:.2f} = {expected_total:.2f}, "
                f"but invoice total is {total:.2f}"
            )

    # 7. Validate invoice date
    inv_date = parse_date(inv.get("invoice_date"))

    if inv.get("invoice_date") and inv_date is None:
        problems.append("Invoice date is not a valid YYYY-MM-DD date")

    if inv_date and inv_date > date.today():
        problems.append("Invoice date is in the future")

    if inv_date and (date.today() - inv_date).days > 365:
        problems.append("Invoice is more than 1 year old")

    # 8. Validate due date
    due_value = inv.get("due_date")
    due_date = parse_date(due_value)

    if due_value and due_date is None:
        problems.append("Due date is not a valid YYYY-MM-DD date")

    if inv_date and due_date and due_date < inv_date:
        problems.append("Due date is before invoice date")

    # 9. Duplicate check
    key = invoice_key(
        inv.get("vendor"),
        inv.get("invoice_number")
    )

    if key in seen and all(key):
        problems.append(DUPLICATE_PROBLEM)

    return problems


def is_duplicate(problems):
    return DUPLICATE_PROBLEM in problems


def verdict(problems):
    if is_duplicate(problems):
        return "DUPLICATE INVOICE"

    if problems:
        return "NEEDS A HUMAN LOOK"

    return "SAFE TO APPROVE"
