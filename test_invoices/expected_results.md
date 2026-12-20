# Answer key (what the tool SHOULD say)

| File | What is special | Expected verdict |
|---|---|---|
| inv1_clean.pdf | Correct invoice (ABC Supplies Ltd, INV-1001, total 110.00) | SAFE TO APPROVE |
| inv2_wrong_total.pdf | Items + tax = 110.00 but total says 150.00 | NEEDS A HUMAN LOOK (total mismatch) |
| inv3_duplicate_of_1.pdf | Same vendor + same number as inv1 | NEEDS A HUMAN LOOK (duplicate), only if inv1 was processed first |
| inv4_missing_number.pdf | No invoice number printed | NEEDS A HUMAN LOOK (missing field) |
| inv5_line_math_error.pdf | Laptop Stand: 3 x 40.00 = 120.00 but line says 150.00 | NEEDS A HUMAN LOOK (line math) |
| inv6_future_date.pdf | Invoice date is 2027-06-15 (future) | NEEDS A HUMAN LOOK (future date) |
| inv7_messy_scan.png | Rotated, blurry, noisy scan. Correct numbers: 60 + 35 + 50 = 145, tax 14.50, total 159.50 | SAFE if the AI reads it right, otherwise NEEDS A HUMAN LOOK. Check every number yourself. |
