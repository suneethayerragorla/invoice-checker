
import json
import os
import sys
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Load API key from local .env file
load_dotenv(dotenv_path=Path(__file__).with_name(".env"))


MODEL = "gemini-3.5-flash-lite"

MAX_RETRIES = 3


def get_api_key():
    """Get Gemini API key securely."""

    key = os.getenv("GEMINI_API_KEY")

    if not key:
        try:
            import streamlit as st
            key = st.secrets.get("GEMINI_API_KEY")
        except Exception:
            key = None

    return key


def get_client():
    """Create Gemini client."""

    api_key = get_api_key()

    if not api_key:
        raise ValueError("GEMINI_API_KEY is not configured.")

    return genai.Client(
        api_key=api_key,
        http_options=types.HttpOptions(timeout=90000)
    )


PROMPT = """
You are reading a supplier invoice.

Extract the invoice information carefully.

Rules:
- Return ONLY valid JSON.
- Never guess or invent information.
- If a value is not clearly visible, use null.
- Dates must use YYYY-MM-DD format.
- Money values must be plain numbers.
- Keep line items separate.

Return this JSON structure:

{
    "vendor": null,
    "invoice_number": null,
    "invoice_date": null,
    "due_date": null,
    "currency": null,
    "line_items": [
        {
            "description": null,
            "quantity": null,
            "unit_price": null,
            "amount": null
        }
    ],
    "subtotal": null,
    "tax": null,
    "total": null
}
"""


def guess_mime(path):
    """Identify uploaded file type."""

    path = path.lower()

    if path.endswith(".pdf"):
        return "application/pdf"

    if path.endswith(".png"):
        return "image/png"

    if path.endswith((".jpg", ".jpeg")):
        return "image/jpeg"

    raise ValueError("Use a PDF, PNG or JPG file.")


def extract_invoice(file_bytes, mime_type):
    """Read invoice using Gemini with temporary error retries."""

    try:
        client = get_client()

        for attempt in range(MAX_RETRIES):

            try:

                response = client.models.generate_content(
                    model=MODEL,
                    contents=[
                        types.Part.from_bytes(
                            data=file_bytes,
                            mime_type=mime_type
                        ),
                        PROMPT,
                    ],
                    config=types.GenerateContentConfig(
                        response_mime_type="application/json"
                    ),
                )

                if not response.text:
                    return None, "AI returned an empty response."

                data = json.loads(response.text)

                if not isinstance(data, dict):
                    return None, "AI returned an invalid invoice structure."

                data["_model"] = MODEL

                return data, None

            except Exception as error:

                error_text = str(error).upper()

                temporary_error = (
                    "503" in error_text
                    or "UNAVAILABLE" in error_text
                    or "INTERNAL" in error_text
                    or "500" in error_text
                )

                if temporary_error and attempt < MAX_RETRIES - 1:

                    wait_seconds = 2 ** (attempt + 1)

                    print(
                        f"Gemini temporarily unavailable. "
                        f"Retrying in {wait_seconds} seconds..."
                    )

                    time.sleep(wait_seconds)
                    continue

                raise

    except json.JSONDecodeError:

        print("GEMINI ERROR: Invalid JSON response.")

        return None, "AI returned invalid JSON."

    except Exception as error:

        print("GEMINI ERROR TYPE:", type(error).__name__)
        print("GEMINI ERROR DETAILS:", str(error)[:500])

        error_text = str(error).upper()

        if "401" in error_text or "UNAUTHENTICATED" in error_text:
            return None, (
                "Gemini API authentication failed. "
                "Check your API key configuration."
            )

        if "403" in error_text or "PERMISSION_DENIED" in error_text:
            return None, (
                "Gemini API permission denied. "
                "Check your API access."
            )

        if "429" in error_text or "RESOURCE_EXHAUSTED" in error_text:
            return None, (
                "Gemini API quota is exhausted. "
                "Try again later."
            )

        if "503" in error_text or "UNAVAILABLE" in error_text:
            return None, (
                "Gemini is temporarily unavailable even after retries. "
                "Please try again later."
            )

        return None, (
            "AI could not read this invoice. "
            "Please check it manually."
        )


if __name__ == "__main__":

    if len(sys.argv) < 2:
        print("Usage: py extract.py invoice.pdf")
        sys.exit(1)

    path = sys.argv[1]

    try:

        with open(path, "rb") as file:

            data, error = extract_invoice(
                file.read(),
                guess_mime(path)
            )

        if error:
            print("AI failed:", error)

        else:
            print(json.dumps(data, indent=2))

    except Exception as error:

        print("FILE ERROR:", str(error))
