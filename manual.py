
import math
import pandas as pd
import streamlit as st


EMPTY_ITEMS = pd.DataFrame(
    {
        "description": [""],
        "quantity": [None],
        "unit_price": [None],
        "amount": [None],
    }
)


def _text(value):
    """Convert empty text into None."""

    if value is None:
        return None

    value = str(value).strip()

    return value if value else None


def _num(value):
    """Convert a value into a valid number or None."""

    if value is None:
        return None

    try:
        number = float(value)

        if not math.isfinite(number):
            return None

        return number

    except (TypeError, ValueError):
        return None


def build_invoice(
    vendor,
    invoice_number,
    invoice_date,
    due_date,
    currency,
    subtotal,
    tax,
    total,
    items_df
):
    """Create invoice data in the same format as Gemini."""

    items = []

    for row in items_df.to_dict("records"):

        description = _text(row.get("description"))
        quantity = _num(row.get("quantity"))
        unit_price = _num(row.get("unit_price"))
        amount = _num(row.get("amount"))

        if (
            description is None
            and quantity is None
            and unit_price is None
            and amount is None
        ):
            continue

        items.append(
            {
                "description": description or "",
                "quantity": quantity,
                "unit_price": unit_price,
                "amount": amount,
            }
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
    """Display the manual invoice form."""

    st.subheader("Enter invoice details manually")

    st.caption(
        "Check the original invoice and enter its details carefully. "
        "The same validation rules will be applied."
    )

    with st.form("manual_form"):

        col1, col2, col3 = st.columns(3)

        vendor = col1.text_input("Vendor")

        invoice_number = col2.text_input(
            "Invoice number"
        )

        currency = col3.text_input(
            "Currency (example: USD)"
        )

        col4, col5 = st.columns(2)

        invoice_date = col4.text_input(
            "Invoice date (YYYY-MM-DD)"
        )

        due_date = col5.text_input(
            "Due date (YYYY-MM-DD)"
        )

        st.write("**Line items**")

        items_df = st.data_editor(
            EMPTY_ITEMS,
            num_rows="dynamic",
            hide_index=True,
            key="manual_items"
        )

        col6, col7, col8 = st.columns(3)

        subtotal = col6.number_input(
            "Subtotal",
            value=None,
            step=0.01,
            format="%.2f"
        )

        tax = col7.number_input(
            "Tax",
            value=None,
            step=0.01,
            format="%.2f"
        )

        total = col8.number_input(
            "Total",
            value=None,
            step=0.01,
            format="%.2f"
        )

        submitted = st.form_submit_button(
            "Check these details",
            type="primary"
        )

    if submitted:

        return build_invoice(
            vendor,
            invoice_number,
            invoice_date,
            due_date,
            currency,
            subtotal,
            tax,
            total,
            items_df
        )

    return None
