# Verification Log
## The Invoice That Almost Got Paid

I tested the application using seven invoice scenarios, including normal invoices, incorrect calculations, missing fields, duplicate invoices, future dates and a difficult scan.

| Test | Scenario | Expected result | Actual result | Status |
|---|---|---|---|---|
| inv1_clean | Normal invoice with correct details | SAFE TO APPROVE | SAFE TO APPROVE | Passed |
| inv2_wrong_total | Invoice total does not match subtotal + tax (100 + 10 = 110, but invoice says 150) | NEEDS A HUMAN LOOK | NEEDS A HUMAN LOOK | Passed |
| inv3_duplicate_of_1 | Re-upload of an invoice already approved | Duplicate warning / human review | Possible duplicate detected after inv1 was approved | Passed |
| inv4_missing_number | Invoice number is missing | NEEDS A HUMAN LOOK | NEEDS A HUMAN LOOK: missing invoice_number | Passed |
| inv5_line_math_error | Line calculation is incorrect (3 × 40 = 120, but invoice says 150) | NEEDS A HUMAN LOOK | NEEDS A HUMAN LOOK | Passed |
| inv6_future_date | Invoice date is in the future | NEEDS A HUMAN LOOK | NEEDS A HUMAN LOOK: future date detected | Passed after retry |
| inv7_messy_scan | Poor-quality or difficult-to-read invoice scan | Extract information if readable; otherwise require human review | AI extraction could not complete because of quota (429) and server (503) errors. Manual entry was offered. | Not fully tested |

### How I checked the results

- Compared extracted invoice information with the values in the test PDFs.
- Checked subtotal, tax and total calculations.
- Checked whether missing invoice numbers were flagged.
- Re-uploaded an approved invoice to test duplicate detection.
- Used an invoice with a future date to test date validation.
- Observed the application's behaviour when Gemini extraction failed.

### What went wrong and what I learned

**1. AI service availability**

Some extraction attempts failed because of Gemini API quota limits (429) and temporary server errors (503). One initial attempt also returned a 504 timeout.

I retried the affected tests. The future-date validation worked on a successful retry.

**2. Duplicate detection depends on approval history**

When inv1 had not yet been approved, uploading inv3 did not identify it as a duplicate. This was expected because the application compares invoices against previously approved records only.

After inv1 was approved, the duplicate check detected the matching invoice.

**3. Difficult invoice scans**

The messy scan could not be processed successfully by AI during testing. The application offered manual entry instead of treating the invoice as safe to approve.

I have not marked this test as passed because successful extraction and manual-entry completion were not verified.

### Overall result

The application successfully demonstrated the main invoice validation and duplicate-detection workflows. Testing also exposed external AI service limitations and the importance of keeping a human involved when information cannot be verified.

The final approval decision remains with the clerk.