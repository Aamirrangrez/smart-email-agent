"""Quick test to verify Gemini API key and model work correctly."""
import os
from dotenv import load_dotenv
load_dotenv()

from google import genai
from google.genai import types

api_key = os.getenv("GEMINI_API_KEY")
print(f"API Key present: {bool(api_key)}")
print(f"API Key starts with: {api_key[:10]}...")

client = genai.Client(api_key=api_key)

# Test with gemini-2.0-flash
try:
    response = client.models.generate_content(
        model="gemini-2.0-flash",
        contents="Classify this email: Subject: 50% Off Summer Sale. Reply with JSON: {\"category\": \"NEWSLETTER\"}",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )
    print(f"\n[SUCCESS] gemini-2.0-flash works!")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"\n[FAILED] gemini-2.0-flash: {e}")

# Also test gemini-2.0-flash-lite (lower tier, higher quota)
try:
    response = client.models.generate_content(
        model="gemini-2.0-flash-lite",
        contents="Classify this email: Subject: 50% Off Summer Sale. Reply with JSON: {\"category\": \"NEWSLETTER\"}",
        config=types.GenerateContentConfig(
            response_mime_type="application/json",
            temperature=0.2,
        ),
    )
    print(f"\n[SUCCESS] gemini-2.0-flash-lite works!")
    print(f"Response: {response.text}")
except Exception as e:
    print(f"\n[FAILED] gemini-2.0-flash-lite: {e}")
