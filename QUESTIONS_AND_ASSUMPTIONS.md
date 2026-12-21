# Questions and Assumptions

## 1. Questions for the City Council

Before developing a production-ready invoice verification system, I would ask the council:

1. **Supported formats:** Should the application accept only PDF invoices, or also scanned images and other formats?
2. **Required information:** Which invoice fields are mandatory for verification?
3. **Duplicate detection:** Should duplicate detection use invoice number, vendor name, invoice amount, PDF content, or a combination?
4. **Comparison history:** Should new invoices be compared against all uploaded invoices or only previously approved invoices?
5. **Unreadable invoices:** What should happen when an invoice is unclear or AI cannot extract its details?
6. **Approval process:** Should the application automatically approve invoices or always require a staff member's approval?
7. **User permissions:** Who should be allowed to approve, reject, or undo an approval?
8. **Data retention:** How long should invoice records and uploaded documents be stored?
9. **System integration:** Should the application connect to an existing accounting or payment system?

## 2. Assumptions Made

Since the above details were not provided, I made the following assumptions for this prototype:

1. The application accepts supplier invoices in PDF format.
2. Google Gemini AI extracts structured information from uploaded invoices.
3. Python validation checks required fields, dates, invoice totals, and calculation consistency.
4. Duplicate detection compares an uploaded invoice with previously approved invoices.
5. An invoice is considered a possible duplicate if its PDF content hash matches or its vendor name and invoice number match an approved record.
6. Missing, unreadable, or inconsistent information is marked as **NEEDS A HUMAN LOOK**.
7. The application does not automatically approve or pay invoices. The staff member makes the final approval decision.
8. An approved invoice can be undone so that it can be reviewed again.
9. Manual entry is available as a fallback when AI extraction is unsuccessful.

## 3. Scope of This Prototype

This project demonstrates the basic invoice verification workflow using AI extraction, automatic validation, duplicate detection, and human approval.

It is a prototype, not a complete production accounting system. Additional security, user permissions, document retention policies, and accounting-system integration would need to be addressed before real-world deployment.