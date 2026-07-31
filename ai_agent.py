import json
import time
from google import genai
from google.genai import types
from groq import Groq
import config

class AIAgent:
    def __init__(self):
        self.system_prompt = self._load_prompt()
        self.gemini_model = "gemini-2.0-flash"
        self.groq_model = "llama-3.3-70b-versatile"

        # Initialize Gemini client if key is available
        self.gemini_client = None
        if config.GEMINI_API_KEY:
            try:
                self.gemini_client = genai.Client(api_key=config.GEMINI_API_KEY)
            except Exception as e:
                print(f"[AI] Gemini init failed: {e}")

        # Initialize Groq client if key is available
        self.groq_client = None
        if config.GROQ_API_KEY:
            try:
                self.groq_client = Groq(api_key=config.GROQ_API_KEY)
            except Exception as e:
                print(f"[AI] Groq init failed: {e}")

        if self.gemini_client:
            print(f"[AI] Primary: Gemini ({self.gemini_model}) | Fallback: Groq ({self.groq_model})")
        elif self.groq_client:
            print(f"[AI] Primary: Groq ({self.groq_model})")
        else:
            print("[AI] WARNING: No AI provider configured!")

    def _load_prompt(self):
        prompt_path = config.BASE_DIR / "prompts" / "system_prompt.txt"
        if prompt_path.exists():
            with open(prompt_path, "r", encoding="utf-8") as f:
                return f.read()
        return "You are an email processing assistant. Categorize emails and output JSON."

    def _build_user_content(self, email_data):
        return f"""Email Sender: {email_data['sender']}
Email Subject: {email_data['subject']}
Email Date: {email_data['date']}
Email Snippet: {email_data['snippet']}
Email Body:
{email_data['body']}"""

    def _try_gemini(self, email_data, max_retries=2):
        """Try Gemini API. Returns result dict or None on failure."""
        if not self.gemini_client:
            return None

        user_content = self._build_user_content(email_data)
        for attempt in range(max_retries):
            try:
                response = self.gemini_client.models.generate_content(
                    model=self.gemini_model,
                    contents=user_content,
                    config=types.GenerateContentConfig(
                        system_instruction=self.system_prompt,
                        response_mime_type="application/json",
                        temperature=0.2,
                    ),
                )
                result = json.loads(response.text)
                print(f"      [AI] Used: Gemini ({self.gemini_model})")
                return result
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "RESOURCE_EXHAUSTED" in error_str:
                    if attempt < max_retries - 1:
                        wait = 20
                        print(f"      [GEMINI] Rate limited. Waiting {wait}s... (attempt {attempt+1}/{max_retries})")
                        time.sleep(wait)
                    else:
                        print(f"      [GEMINI] Quota exhausted - switching to Groq fallback.")
                        return None
                elif "404" in error_str or "NOT_FOUND" in error_str:
                    print(f"      [GEMINI] Model unavailable - switching to Groq fallback.")
                    return None
                else:
                    print(f"      [GEMINI] Error: {e} - switching to Groq fallback.")
                    return None
        return None

    def _try_groq(self, email_data, max_retries=2):
        """Try Groq API. Returns result dict or None on failure."""
        if not self.groq_client:
            return None

        user_content = self._build_user_content(email_data)
        for attempt in range(max_retries):
            try:
                chat = self.groq_client.chat.completions.create(
                    model=self.groq_model,
                    messages=[
                        {"role": "system", "content": self.system_prompt},
                        {"role": "user", "content": user_content}
                    ],
                    response_format={"type": "json_object"},
                    temperature=0.2,
                    max_tokens=512,
                )
                result = json.loads(chat.choices[0].message.content)
                print(f"      [AI] Used: Groq ({self.groq_model})")
                return result
            except Exception as e:
                error_str = str(e)
                if "429" in error_str or "rate_limit" in error_str.lower():
                    if attempt < max_retries - 1:
                        wait = 15
                        print(f"      [GROQ] Rate limited. Waiting {wait}s... (attempt {attempt+1}/{max_retries})")
                        time.sleep(wait)
                    else:
                        print(f"      [GROQ] Rate limit reached. Will retry next run.")
                        return None
                else:
                    print(f"      [GROQ] Error: {e}")
                    return None
        return None

    def analyze_email(self, email_data):
        """
        Analyze email with Gemini first, auto-fallback to Groq if quota exceeded.
        Returns structured JSON decision or _FAILED if all providers fail.
        """
        # Try Gemini first
        result = self._try_gemini(email_data)

        # If Gemini fails, fall back to Groq
        if result is None:
            print(f"      [FALLBACK] Trying Groq...")
            result = self._try_groq(email_data)

        # If both fail, skip this email (retry next run)
        if result is None:
            return {
                "category": "_FAILED",
                "reasoning": "All AI providers failed - will retry next run",
                "invoice_data": None,
                "draft_reply": None,
                "should_track_followup": False
            }

        return result
