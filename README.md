# 🧾 Invoice Checker

An AI-powered invoice verification application that helps identify duplicate invoices and possible errors before approval.

## 📌 Project Overview

Invoice Checker helps staff verify supplier invoices uploaded as PDF files.

The application uses AI to extract invoice details and automatic validation checks to identify potential problems. The final approval decision remains with the human user.

## 🌐 Live Application

Try the Invoice Checker application:

[Open Invoice Checker](https://invoice-checker-gbxwqmhfuvb9aq8e8hgbqi.streamlit.app/)

## 🎥 Project Demo

Watch the project demonstration:

[Watch Invoice Checker Demo](https://www.loom.com/share/b989789681c643fda5d7e1b14ffb8ff3)

## 🎯 Problem Statement

Manually checking supplier invoices can lead to typing mistakes, missed errors, and duplicate payments.

This application helps reduce those risks through AI-based extraction and automatic verification.

## ✨ Key Features

- Upload supplier invoices in PDF format.
- Extract invoice details using Google Gemini AI.
- Identify duplicate invoices.
- Validate invoice totals and important fields.
- Display SAFE TO APPROVE for invoices that pass automatic checks.
- Display DUPLICATE INVOICE for previously approved duplicates.
- Display NEEDS A HUMAN LOOK when manual verification is required.
- Approve invoices manually.
- Undo an approval when necessary.
- Maintain a record of approved invoices.

## 🛠️ Technologies Used

- Python
- Streamlit
- Google Gemini API
- SQLite
- PyMuPDF
- Git and GitHub

## ⚙️ How It Works

1. Upload a supplier invoice PDF.
2. AI extracts the invoice information.
3. Automatic checks validate the extracted details.
4. The application checks for previously approved duplicates.
5. A verification result is displayed.
6. The user reviews the invoice and makes the final approval decision.

## 🚦 Verification Results

| Result | Meaning |
|---|---|
| SAFE TO APPROVE | All automatic checks passed. |
| DUPLICATE INVOICE | Matches a previously approved invoice. |
| NEEDS A HUMAN LOOK | Requires manual verification. |

## ▶️ Run Locally

1. Clone the repository:

   `git clone YOUR_GITHUB_REPOSITORY_URL`

2. Open the project folder:

   `cd invoice-checker`

3. Install dependencies:

   `pip install -r requirements.txt`

4. Create a `.env` file and add your Gemini API key:

   `GEMINI_API_KEY=your_api_key_here`

5. Start the application:

   `streamlit run app.py`

**Important:** Never upload your `.env` file or API key to GitHub.

## 🧪 Testing

The project includes tests for invoice validation and duplicate detection.

Run the tests using:

`py -m pytest`

## 👩‍💻 Project Status

Developed as part of a SmartDocs technical assignment.

The application supports AI-based invoice extraction, automatic verification, duplicate detection, and human approval.
## 📸 Application Screenshots

### Clean Invoice
![Clean Invoice](screenshots/clean-invoice.png)

### Duplicate Invoice
![Duplicate Invoice](screenshots/duplicate-invoice.png)

### Human Review
![Human Review](screenshots/human-review.png)

### Approved Invoices
![Approved Invoices](screenshots/approved-invoices.png)

### Undo Approval
![Undo Approval](screenshots/undo-approval.png)
## 🧠 Design Choices

- **Google Gemini AI:** Used to extract structured invoice details from uploaded PDF files.
- **Python validation:** Used separate checks to verify required fields, invoice dates, totals, and calculation consistency.
- **SQLite database:** Used to maintain approved invoice records and support duplicate detection.
- **Human approval:** The application does not automatically approve or pay invoices. The user makes the final decision.
- **Manual entry:** Provided as a fallback when AI extraction is unavailable or unsuccessful.

## 📋 Assumptions

- The first version supports supplier invoices in PDF format.
- Invoice details are extracted using Google Gemini AI.
- An invoice is considered a possible duplicate when its PDF content hash matches a previously approved invoice, or when its vendor name and invoice number match an approved record.
- Duplicate detection checks previously approved invoices, not every uploaded invoice.
- Missing, unreadable, or inconsistent information requires human review.
- The final approval decision always belongs to the user.

## ⚠️ Known Limitations

- The current version supports PDF invoices only.
- AI extraction depends on Gemini API availability and usage limits.
- Poor-quality or unclear scanned invoices may not be extracted correctly.
- Duplicate detection depends on the invoice records available in the local database.
- The application is a prototype and does not directly connect to a real accounting or payment system.
- The application does not make payments or automatically approve invoices.