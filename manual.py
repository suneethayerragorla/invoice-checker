import pandas as pd
import streamlit as st

EMPTY_ITEMS = pd.DataFrame(
    {
        "description": [""],
        "quantity": [float("nan")],
        "unit_price": [float("nan")],
        "amount": [float("nan")],
    }
)


def _text(value):
    """Clean text typed by the clerk. Empty text becomes None."""
    if value is None or (not isinstance(value, str) and pd.isna(value)):
        return None
    value = str(value).strip()
    return value or None


def _num(value):
    """Turn a table or form value into a float, or None if it is empty."""
    if value is None or pd.isna(value):
        return None
    return float(value)


def build_invoice(vendor, invoice_number, invoice_date, due_date, currency,
                  subtotal, tax, total, items_df):
    """Put what the clerk typed into the same shape the AI returns."""
    items = []
    for row in items_df.to_dict("records"):
        desc = _text(row.get("description"))
        qty = _num(row.get("quantity"))
        price = _num(row.get("unit_price"))
        amount = _num(row.get("amount"))
        if desc is None and qty is None and price is None and amount is None:
            continue  # skip empty rows
        items.append(
            {"description": desc or "", "quantity": qty,
             "unit_price": price, "amount": amount}
        )
    return {
        "vendor": _text(vendor),
        "invoice_number": _text(invoice_number),
        "invoice_date": _text(invoice_date),
        "due_date": _text(due_date),
        "currency": _text(currency),
        "line_items": items,
        "subtotal": _num(subtotal),
        "tax": _num(tax),
        "total": _num(total),
    }


def manual_form():
    """Show the form. Returns the invoice dict when submitted, otherwise None."""
    st.subheader("Enter the invoice details by hand")
    st.caption(
        "Look at the invoice and type what it says. "
        "The same safety checks run on what you type."
    )
    with st.form("manual_form"):
        c1, c2, c3 = st.columns(3)
        vendor = c1.text_input("Vendor")
        invoice_number = c2.text_input("Invoice number")
        currency = c3.text_input("Currency (for example USD)")
        c4, c5 = st.columns(2)
        invoice_date = c4.text_input("Invoice date (YYYY-MM-DD)")
        due_date = c5.text_input("Due date (YYYY-MM-DD)")
        st.write("**Line items** (use the empty row at the bottom to add more)")
        items_df = st.data_editor(
            EMPTY_ITEMS, num_rows="dynamic", hide_index=True, key="manual_items"
        )
        c6, c7, c8 = st.columns(3)
        subtotal = c6.number_input("Subtotal", value=None, step=0.01, format="%.2f")
        tax = c7.number_input("Tax", value=None, step=0.01, format="%.2f")
        total = c8.number_input("Total", value=None, step=0.01, format="%.2f")
        submitted = st.form_submit_button("Check these details", type="primary")
    if submitted:
        return build_invoice(
            vendor, invoice_number, invoice_date, due_date, currency,
            subtotal, tax, total, items_df,
        )
    return None
