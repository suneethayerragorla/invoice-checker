# Verification log

| Invoice | Expected | Tool said | Right? | Notes |
|---|---|---|---|---|
| inv1_clean | Safe | Safe | Yes | Read by AI, all fields correct |
| inv2_wrong_total | Needs look | Needs look: items 100 + tax 10 = 110, invoice says 150 | Yes | Read by AI, all fields correct |
| inv3_duplicate_of_1 | Needs look | Needs look: possible duplicate | Yes | Works only after inv1 is approved |
| inv4_missing_number | Needs look | Needs look: missing invoice_number | Yes | |
| inv5_line_math_error | Needs look | Needs look: 3 x 40 = 120, invoice says 150 | Yes | |
| inv6_future_date | Needs look | Needs look: date in the future | Yes | First batch run failed (AI 504), re-run proved the date rule |
| inv7_messy_scan | Safe if read correctly | AI could not read it (429 quota, 503 busy) | Not tested | Tool failed safely and offered manual entry |

What went wrong: free AI quota and busy servers. inv3 showed "safe" when inv1 had not been approved yet, because duplicates are only compared with approved invoices.