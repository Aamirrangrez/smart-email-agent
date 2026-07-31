"""Test Groq API is working correctly."""
from groq import Groq
import json

client = Groq(api_key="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")

test_emails = [
    {"subject": "50% Off Summer Sale - Ends Tonight!", "body": "Don't miss our biggest sale. Promo code SUMMER50. Click to unsubscribe."},
    {"subject": "CRITICAL: Server Downtime Warning", "body": "URGENT: Primary database node #2 has stopped responding. Reboot required immediately."},
    {"subject": "Receipt #8841 - Cloud Server Subscription", "body": "Vendor: CloudHost Technologies. Total Amount: $49.00 USD. Invoice Date: July 31, 2026."},
    {"subject": "Meeting Inquiry for Next Week", "body": "Hi Aamir, I would like to schedule a 30-minute call to discuss a project collaboration. What time works?"},
]

system_prompt = open("prompts/system_prompt.txt", "r").read()

for email in test_emails:
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Subject: {email['subject']}\nBody: {email['body']}"}
        ],
        response_format={"type": "json_object"},
        temperature=0.2,
        max_tokens=256,
    )
    result = json.loads(response.choices[0].message.content)
    print(f"Subject: {email['subject'][:40]}")
    print(f"  -> Category: {result.get('category')} | Reason: {result.get('reasoning','')[:60]}")
    print()

print("Groq test complete!")
