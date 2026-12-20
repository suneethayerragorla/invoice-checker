import os
import sys
from extract import extract_invoice, guess_mime
from checks import check_invoice, verdict

FOLDER = "test_invoices"
seen = set()  # remembers vendor + invoice number of invoices already processed

# If you type file names after the command, run only those (in that order).
# If you type nothing, run every invoice in the folder.
if len(sys.argv) > 1:
    names = sys.argv[1:]
else:
    names = sorted(os.listdir(FOLDER))

for name in names:
    if not name.lower().endswith((".pdf", ".png", ".jpg", ".jpeg")):
        continue

    print("=" * 60)
    print("FILE:", name)

    with open(os.path.join(FOLDER, name), "rb") as f:
        data, error = extract_invoice(f.read(), guess_mime(name))

    if error:
        print("AI FAILED:", error)
        print("VERDICT: NEEDS A HUMAN LOOK (AI could not read it)")
        continue

    problems = check_invoice(data, seen)

    # remember this invoice so a later copy is flagged as a duplicate
    if data.get("vendor") and data.get("invoice_number"):
        seen.add((str(data["vendor"]).strip().lower(),
                  str(data["invoice_number"]).strip().lower()))

    print("Vendor:", data.get("vendor"), "| No:", data.get("invoice_number"),
          "| Date:", data.get("invoice_date"), "| Total:", data.get("total"))
    print("VERDICT:", verdict(problems))
    for p in problems:
        print("  -", p)