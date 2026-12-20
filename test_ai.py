from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
client = genai.Client(
    http_options=types.HttpOptions(timeout=120000)  # 2 minutes
)

print("Asking with generate_content...")
response = client.models.generate_content(
    model="gemini-3.8-flash",
    contents="Say hello in 3 words",
)
print(response.text)