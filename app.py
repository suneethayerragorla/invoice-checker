
import hashlib

import pandas as pd
import streamlit as st

import database
from checks import check_invoice, is_duplicate, verdict
from extract import extract_invoice, guess_mime
from manual import manual_form


st.set_page_config(
    page_title="Invoice Checker",
    page_icon="🧾",
    layout="wide"
)

st.title("🧾 Invoice Checker")

st.caption(
    "Upload a supplier invoice. AI reads the details, "
    "automatic checks identify possible problems, "
    "and you make the final approval decision."
)


def fmt(value):
    return "-" if value is None else str(value)


def show_manual_form(upload_hash):
    """Collect invoice details manually and run the same checks."""

    data = manual_form()

    if data is not None:
        problems = check_invoice(data, database.get_seen())

        st.session_state["result"] = {
            "data": data,
            "error": None,
            "problems": problems,
            "approved": False,
            "remembered": False,
            "source": "manual",
            "file_hash": upload_hash,
        }

        st.session_state.pop("manual_mode", None)
        st.rerun()


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.header("Approved invoices")

    approved_invoices = database.get_approved()

    st.write(
        f"Remembered for duplicate checks: "
        f"**{len(approved_invoices)}**"
    )

    st.caption(
        "Only invoices approved by the clerk are remembered."
    )

    if not approved_invoices:

        st.info("No approved invoices yet.")

    else:

        for index, invoice in enumerate(approved_invoices):

            st.divider()

            st.write(
                f"**{invoice['vendor'] or 'Unknown vendor'}**"
            )

            st.caption(
                f"Invoice number: "
                f"{invoice['invoice_number'] or '-'}"
            )

            st.caption(
                f"Total: {fmt(invoice['total'])}"
            )

            st.caption(
                f"Approved at: {invoice['approved_at']}"
            )

            if st.button(
                "↩ Undo Approval",
                key=f"undo_approval_{index}_{invoice['vendor_key']}_{invoice['number_key']}",
                use_container_width=True
            ):

                removed = database.undo_approval(
                    {
                        "vendor": invoice["vendor"],
                        "invoice_number": invoice["invoice_number"],
                    },
                    invoice["file_hash"]
                )

                if removed:

                    # Clear the current result so the invoice
                    # can be checked again after undo.
                    st.session_state.pop("result", None)
                    st.session_state.pop("manual_mode", None)

                    st.session_state["approval_undo_message"] = (
                        f"Approval cancelled for invoice "
                        f"{invoice['invoice_number']}."
                    )

                else:

                    st.session_state["approval_undo_message"] = (
                        "Could not undo approval. "
                        "The approved record was not found."
                    )

                st.rerun()

    if st.session_state.get("approval_undo_message"):

        st.success(
            st.session_state.pop("approval_undo_message")
        )

    st.divider()

    if st.button("Clear memory (demo only)"):

        database.clear()

        st.session_state.pop("result", None)
        st.session_state.pop("manual_mode", None)

        st.rerun()


# ---------------- FILE UPLOAD ----------------

uploaded = st.file_uploader(
    "Upload an invoice (PDF, PNG or JPG)",
    type=["pdf", "png", "jpg", "jpeg"]
)

if uploaded is None:
    st.info("Upload an invoice to begin.")
    st.stop()


file_bytes = uploaded.getvalue()
upload_hash = hashlib.sha256(file_bytes).hexdigest()


# New file -> clear the previous result
if st.session_state.get("upload_hash") != upload_hash:

    st.session_state["upload_hash"] = upload_hash

    st.session_state.pop("result", None)
    st.session_state.pop("manual_mode", None)


result = st.session_state.get("result")


# ---------------- EXACT FILE DUPLICATE CHECK ----------------

same_upload_already_approved = (
    result is not None
    and result.get("approved")
    and result.get("file_hash") == upload_hash
)


if (
    upload_hash in database.get_seen_hashes()
    and not same_upload_already_approved
):

    st.error(
        "🚫 DUPLICATE INVOICE: this exact file "
        "has already been approved."
    )

    st.caption(
        "This file matches a previously approved invoice. "
        "It cannot be approved again."
    )

    st.info(
        "To cancel its approval, open the Approved invoices "
        "section in the sidebar and click Undo Approval "
        "next to the invoice."
    )

    st.stop()


# ---------------- IMAGE PREVIEW ----------------

if uploaded.type.startswith("image/"):

    with st.expander("Preview uploaded invoice"):
        st.image(uploaded)


# ---------------- MANUAL ENTRY MODE ----------------

if "result" not in st.session_state:

    if st.session_state.get("manual_mode"):

        show_manual_form(upload_hash)

        if st.button("Back to AI reading"):

            st.session_state.pop("manual_mode", None)
            st.rerun()

        st.stop()

    # ---------------- READ OR MANUAL BUTTONS ----------------

    col_a, col_b = st.columns(2)

    read_clicked = col_a.button(
        "Read and check invoice",
        type="primary"
    )

    manual_clicked = col_b.button(
        "Enter details by hand instead"
    )

    if manual_clicked:

        st.session_state["manual_mode"] = True
        st.rerun()

    if read_clicked:

        with st.spinner("AI is reading the invoice..."):

            data, error = extract_invoice(
                file_bytes,
                guess_mime(uploaded.name)
            )

        if error:

            st.session_state["result"] = {
                "data": None,
                "error": error,
                "problems": [],
                "approved": False,
                "remembered": False,
                "source": "ai",
                "file_hash": upload_hash,
            }

        else:

            problems = check_invoice(
                data,
                database.get_seen()
            )

            st.session_state["result"] = {
                "data": data,
                "error": None,
                "problems": problems,
                "approved": False,
                "remembered": False,
                "source": "ai",
                "file_hash": upload_hash,
            }

        st.rerun()

    st.stop()


# ---------------- DISPLAY RESULT ----------------

result = st.session_state["result"]


# ---------------- AI FAILURE ----------------

if result["error"]:

    st.error(
        "🟠 NEEDS A HUMAN LOOK: "
        "AI could not read this invoice."
    )

    st.warning(result["error"])

    st.caption(
        "Do not approve this invoice using incomplete AI results."
    )

    if st.button("Try the AI again"):

        st.session_state.pop("result", None)
        st.rerun()

    if st.button("Enter details manually"):

        st.session_state["manual_mode"] = True
        st.session_state.pop("result", None)
        st.rerun()

    st.stop()


data = result["data"]
problems = result["problems"]

is_manual = result.get("source") == "manual"


# ---------------- VERDICT ----------------

if is_duplicate(problems):

    st.error(
        "🚫 DUPLICATE INVOICE: "
        "this vendor and invoice number "
        "are already in approved records."
    )

    st.subheader("Why this invoice is a duplicate")

    for problem in problems:
        st.write(f"- {problem}")

    st.warning(
        "This duplicate cannot be approved again. "
        "If you need to cancel the previous approval, "
        "use Undo Approval in the sidebar."
    )

elif problems:

    st.warning(f"⚠️ {verdict(problems)}")

    st.subheader("Why human review is needed")

    for problem in problems:
        st.write(f"- {problem}")

else:

    st.success(f"✅ {verdict(problems)}")

    st.caption(
        "All automatic checks passed. "
        "This is a recommendation, not an automatic approval."
    )


# ---------------- SOURCE INFORMATION ----------------

if is_manual:

    st.info(
        "These details were entered manually by the clerk."
    )

elif data.get("_model"):

    st.caption(
        f"Read by AI model: {data['_model']}"
    )


# ---------------- INVOICE DETAILS ----------------

st.subheader(
    "Details entered by hand"
    if is_manual
    else "What the AI read"
)

col1, col2, col3 = st.columns(3)

col1.metric(
    "Vendor",
    data.get("vendor") or "-"
)

col2.metric(
    "Invoice number",
    data.get("invoice_number") or "-"
)

total = data.get("total")

col3.metric(
    "Total",
    f"{total} {data.get('currency') or ''}"
    if total is not None else "-"
)


col4, col5, col6 = st.columns(3)

col4.metric(
    "Invoice date",
    data.get("invoice_date") or "-"
)

col5.metric(
    "Due date",
    data.get("due_date") or "-"
)

col6.metric(
    "Subtotal / Tax",
    f"{fmt(data.get('subtotal'))} / {fmt(data.get('tax'))}"
)


# ---------------- LINE ITEMS ----------------

items = data.get("line_items") or []

if items:

    st.write("**Line items**")

    st.dataframe(
        pd.DataFrame(items),
        hide_index=True
    )

else:

    st.write("No line items found.")


st.caption(
    "Compare the extracted details with the original invoice."
)


# ---------------- CLERK APPROVAL ----------------

st.subheader("Your decision")


if result["approved"]:

    if result.get("remembered"):

        st.success(
            "Invoice approved and recorded successfully."
        )

    else:

        st.warning(
            "Invoice approved, but it could not be recorded "
            "for future duplicate checks. Vendor and invoice "
            "number are required."
        )


elif is_duplicate(problems):

    st.error(
        "Approval blocked: duplicate invoices cannot "
        "be approved again."
    )


else:

    can_approve = True
    button_label = "Approve invoice"

    if problems:

        can_approve = st.checkbox(
            "I have checked this invoice manually "
            "and want to approve it anyway."
        )

        button_label = "Approve after manual review"

    if st.button(
        button_label,
        disabled=not can_approve
    ):

        # Check again immediately before saving.
        latest_problems = check_invoice(
            data,
            database.get_seen()
        )

        if is_duplicate(latest_problems):

            result["problems"] = latest_problems

            st.error(
                "This invoice is already approved. "
                "Duplicate approval is blocked."
            )

        else:

            saved = database.record(
                data,
                result.get("file_hash")
            )

            if saved:

                result["approved"] = True
                result["remembered"] = True

            else:

                latest_problems = check_invoice(
                    data,
                    database.get_seen()
                )

                if is_duplicate(latest_problems):

                    result["problems"] = latest_problems

                else:

                    result["approved"] = True
                    result["remembered"] = False

        st.rerun()
