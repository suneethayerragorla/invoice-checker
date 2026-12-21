# The Invoice That Almost Got Paid: Y.SUNEETHA

## The problem, in my own words

A city council's accounts team gets hundreds of supplier invoices every week as PDFs and scans. Staff type the details into the payment system by hand, so mistakes slip through. Last month one invoice was paid twice.

They want a small web tool where a clerk uploads an invoice, AI reads it, and the clerk sees the fields (vendor, invoice number, dates, line items, totals). The most important part is that the tool also tells the clerk whether the invoice looks safe to approve or needs a human look. Reading the invoice is the easy part. Helping the clerk trust the result is the real job.

## Questions I asked (and the answers), and questions I'd still ask

I could not ask the council before the deadline, so I wrote my questions down and made assumptions (next section).

1. What file types do invoices come in (PDF, scan, photo, email)? One language and one currency?
2. What does "safe to approve" mean to you? For example: totals match, required fields present, not a duplicate.
3. How do you define a duplicate: same invoice number, or same supplier plus amount plus date?
4. Is there an amount above which a manager must always check?
5. Do you have a list of approved suppliers I can compare against?
6. Can invoices be sent to an outside AI service, or do they contain private data?

Questions I would still ask with more time:

- How many invoices per day, and how fast must the result be?
- Does this tool replace the payment system, or only prepare data for it?
- What happens to a rejected invoice?

## Assumptions I made

- Invoices are PDFs or images (PNG, JPG), in English, in one currency.
- The tool never approves anything by itself. It only gives a recommendation, and the clerk clicks Approve.
- A duplicate means the same vendor plus the same invoice number (ignoring upper/lower case).
- If the AI is unsure, a required field is missing, or the AI call fails, the invoice goes to "Needs a human look". It is never shown as safe.
- An invoice is remembered for duplicate checks only after the clerk approves it.
- Sending sample invoices to an AI service is acceptable for this prototype. All my test invoices are fake.
- This is a prototype: no logins, no connection to a real payment system.

## What I built and how to run it

**How it works**

```
Clerk uploads invoice -> AI reads it (JSON) -> my Python rules check it -> verdict + reasons -> clerk decides
```

The AI only reads the invoice. Fixed Python rules decide the verdict, because rules give the same answer every time and I can test them. I do not ask the AI "is this invoice safe?".

**The checks** (in `checks.py`)

- Required fields present: vendor, invoice number, invoice date, total
- Each line: quantity x unit price = line amount
- Line items + tax = invoice total
- Dates: valid, not in the future, not older than a year, due date not before invoice date
- Duplicate: same vendor + invoice number already approved

Duplicates are shown with a distinct **DUPLICATE** status. An invoice is added to
duplicate history only after approval. After approving, use **Check this invoice
again for duplicates** to recheck the same extracted invoice against that history.

**If the AI cannot read an invoice**

If the free AI quota is used up or the service is busy, the page says "Needs a human look" and shows a form. The clerk types the details in by hand, and the same safety checks run on what they type. The page marks these invoices as "typed in by the clerk, not read by the AI". Nothing is ever approved automatically.

**Files**

| File | What it does |
|---|---|
| `app.py` | The Streamlit page the clerk uses |
|