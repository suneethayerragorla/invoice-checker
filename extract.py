import json
import sys
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

from checks import check_invoice, verdict

load_dotenv()

client = genai.Client(http_options=types.HttpOptions(timeout=90000))  # 90 seconds

MODELS = ["gemini-3.8-flash", "gemini-3.7-flash", "gemini-3.6-flash"]

PROMPT = """You are reading a supplier invoice. Extract the fields below.
Rules:
- Return ONLY valid JSON, nothing else.
- If a field is not clearly visible, use null. NEVER guess or invent values.
- Dates must be in YYYY-MM-DD format.
- Money values must be plain numbers (no currency symbols, no commas).

JSON shape:
{
  "vendor": string or null,
  "invoice_number": string or null,
  "invoice_date": string or null,
  "due_date": string or null,
  "currency": string or null,
  "line_items": [
    {"description": string, "quantity": number or null,
     "unit_price": number or null, "amount": number or null}
  ],
  "subtotal": number or null,
  "tax": number or null,
  "total": number or null
}
"""


def extract_invoice(file_bytes, mime_type):
    """Ask the AI to read the invoice. Returns (data, error_message)."""
    last_error = "unknown error"
    for model in MODELS:
        for attempt in range(1, 3):
            try:
                response = client.models.generate_content(
                    model=model,
                    contents=[
                        types.Part.from_bytes(data=file_bytes, mime_type=mime_type),
                        PROMPT,
                    ],
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json"
                    ),
                )
                return json.loads(response.text), None
            except Exception as e:
                last_error = f"{model}: {str(e)[:150]}"
                if "429" in str(e) or "RESOURCE_EXHAUSTED" in str(e):
                    # quota used up: trying more models only wastes requests
                    return None, "AI quota used up for now. " + last_error
                time.sleep(3)
    return None, last_error


def guess_mime(path):
    p = path.lower()
    if p.endswith(".pdf"):
        return "application/pdf"
    if p.endswith(".png"):
        return "image/png"
    if p.endswith((".jpg", ".jpeg")):
        return "image/jpeg"
    raise ValueError("Use a PDF, PNG or JPG file")


if __name__ == "__main__":
    path = sys.argv[1]
    with open(path, "rb") as f:
        data, error = extract_invoice(f.read(), guess_mime(path))
    if error:
        print("AI failed:", error)
        print("\nVERDICT: NEEDS A HUMAN LOOK (the AI could not read this invoice)")
    else:
        print(json.dumps(data, indent=2))
        problems = check_invoice(data)
        print("\nVERDICT:", verdict(problems))
        for p in problems:
            print(" -", p)