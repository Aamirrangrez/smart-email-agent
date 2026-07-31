import json
import time
from google import genai
from google.genai import types
import config

class AIAgent:
    def __init__(self):
        self.client = genai.Client(api_key=config.GEMINI_API_KEY)
        self.system_prompt = self._load_prompt()
        self.model_name = "gemini-2.0-flash"

    def _load_prompt(self):
        prompt_path = config.BASE_DIR / "prompts" / "system_prompt.txt"
        if prompt_path.exists():
            with open(prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        return "You are an email processing assistant. Categorize emails and output JSON."

    def analyze_email(self, email_data, max_retries=3):
        """Analyzes email using Gemini and returns structured JSON decision."""
        user_content = f"""
Email Sender: {email_data['sender']}
Email Subject: {email_data['subject']}
Email Date: {email_data['date']}
Email Snippet: {email_data['snippet']}
Email Body:
{email_data['body']}
"""
        for attempt in range(max_retries):
            try:
                response = self.client.models.generate_content(
                    model=self.model_name,
                    contents=user_content,
                    config=types.GenerateContentConfig(
                        system_instruction=self.system_prompt,
                        response_mime_type="application/json",
                        temperature=0.2,
                    ),
                )
                return json.loads(response.text)
            except Exception as e:
                error_str = str(e)
                # Handle rate limiting with retry
                if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                    wait_time = 15 * (attempt + 1)
                    print(f"      [RATE LIMIT] Waiting {wait_time}s before retry ({attempt+1}/{max_retries})...")
                    time.sleep(wait_time)
                    continue
                else:
                    print(f"      [AI ERROR] {e}")
                    break

        # Fallback output if all retries fail - use _FAILED so main.py skips this email
        return {
            "category": "_FAILED",
            "reasoning": "AI analysis unavailable - will retry next run",
            "invoice_data": None,
            "draft_reply": None,
            "should_track_followup": False
        }
