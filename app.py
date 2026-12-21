import pandas as pd
import streamlit as st

import database
from checks import check_invoice, verdict
from extract import extract_invoice, guess_mime
from manual import manual_form

st.set_page_config(page_title="Invoice Checker", page_icon="🧾", layout="wide")

st.title("🧾 Invoice Checker")
st.caption(
    "Upload a supplier invoice. The AI reads it, and fixed rules check it. "
    "Nothing is approved automatically: you make the final decision."
)


def fmt(value):
    return "-" if value is None else str(value)


def show_manual_form():
    """Show the manual form. When submitted, run the same checks and store the result."""
    data = manual_form()
    if data is not None:
        problems = check_invoice(data, database.get_seen())
        st.session_state["result"] = {
            "data": data, "error": None, "problems": problems,
            "approved": False, "source": "manual",
        }
        st.session_state.pop("manual_mode", None)
        st.rerun()


# ---------- sidebar ----------
with st.sidebar:
    st.header("Approved invoices")
    st.write(f"Remembered for duplicate checks: **{database.count()}**")
    st.caption("An invoice is remembered only after you click Approve.")
    if st.button("Clear memory (demo only)"):
        database.clear()
        st.session_state.pop("result", None)
        st.rerun()

# ---------- upload ----------
uploaded = st.file_uploader("Upload an invoice (PDF, PNG or JPG)", type=["pdf", "png", "jpg", "jpeg"])

if uploaded is None:
    st.info("Upload an invoice to begin.")
    st.stop()

file_id = f"{uploaded.name}-{uploaded.size}"

# new file uploaded -> forget the previous result
if st.session_state.get("file_id") != file_id:
    st.session_state["file_id"] = file_id
    st.session_state.pop("result", None)
    st.session_state.pop("manual_mode", None)

if uploaded.type.startswith("image/"):
    with st.expander("Preview"):
        st.image(uploaded)

# ---------- read + check (only when a button is clicked) ----------
if "result" not in st.session_state:
    if st.session_state.get("manual_mode"):
        show_manual_form()
        if st.button("Back to AI reading"):
            st.session_state.pop("manual_mode", None)
            st.rerun()
        st.stop()

    col_a, col_b = st.columns(2)
    read_clicked = col_a.button("Read and check invoice", type="primary")
    manual_clicked = col_b.button("Enter details by hand instead")
    if manual_clicked:
        st.session_state["manual_mode"] = True
        st.rerun()
    if read_clicked:
        with st.spinner("The AI is reading the invoice... this can take up to a minute."):
            data, error = extract_invoice(uploaded.getvalue(), guess_mime(uploaded.name))
        if error:
            st.session_state["result"] = {"data": None, "error": error, "problems": [], "approved": False, "source": "ai"}
        else:
            problems = check_invoice(data, database.get_seen())
            st.session_state["result"] = {"data": data, "error": None, "problems": problems, "approved": False, "source": "ai"}
        st.rerun()
    st.stop()

result = st.session_state["result"]

# ---------- AI failed: offer retry or manual entry ----------
if result["error"]:
    st.error("🟠 NEEDS A HUMAN LOOK: the AI could not read this invoice.")
    st.caption(f"Technical detail: {result['error']}")
    if st.button("Try the AI again"):
        st.session_state.pop("result", None)
        st.rerun()
    st.divider()
    show_manual_form()
    st.stop()

data = result["data"]
problems = result["problems"]
is_manual = result.get("source") == "manual"

# ---------- verdict ----------
if problems:
    st.warning(f"⚠️ {verdict(problems)}")
    st.subheader("Why")
    for p in problems:
        st.write(f"- {p}")
else:
    st.success(f"✅ {verdict(problems)}")
    st.caption("All automatic checks passed. This is a recommendation, not an approval.")

if is_manual:
    st.info("These details were typed in by the clerk, not read by the AI. The same checks were run on them.")
elif data.get("_model"):
    st.caption(f"Read by AI model: {data['_model']}")

# ---------- extracted fields ----------
st.subheader("Details entered by hand" if is_manual else "What the AI read")
col1, col2, col3 = st.columns(3)
col1.metric("Vendor", data.get("vendor") or "-")
col2.metric("Invoice number", data.get("invoice_number") or "-")
col3.metric("Total", f"{data.get('total')} {data.get('currency') or ''}" if data.get("total") is not None else "-")

col4, col5, col6 = st.columns(3)
col4.metric("Invoice date", data.get("invoice_date") or "-")
col5.metric("Due date", data.get("due_date") or "-")
col6.metric("Subtotal / Tax", f"{fmt(data.get('subtotal'))} / {fmt(data.get('tax'))}")

items = data.get("line_items") or []
if items:
    st.write("**Line items**")
    st.dataframe(pd.DataFrame(items), hide_index=True)
else:
    st.write("No line items found.")

st.caption("Compare these values with the original invoice before approving.")

# ---------- clerk decision ----------
st.subheader("Your decision")
if result["approved"]:
    st.success("Approved and recorded. A second copy of this invoice will now be flagged as a duplicate.")
else:
    label = "Approve invoice"
    ok = True
    if problems:
        ok = st.checkbox("I have checked this invoice by hand and want to approve it anyway")
        label = "Approve anyway"
    if st.button(label, disabled=not ok):
        saved = database.record(data)
        result["approved"] = True
        if not saved:
            st.warning("Approved, but it has no vendor or invoice number, so it cannot be remembered for duplicate checks.")
        st.rerun()
