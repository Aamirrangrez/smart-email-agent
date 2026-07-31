import sys
import io
import time
from datetime import datetime
import config
from gmail_service import GmailService
from sheets_service import SheetsService
from ai_agent import AIAgent
import followup_tracker

# Fix Windows terminal encoding for emoji/unicode
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8', errors='replace')

def main():
    print("=" * 60)
    print("  SMART INBOX & COMMUNICATION AI AGENT")
    print("=" * 60)

    # Initialize services
    print("[AUTH] Authenticating Gmail Service...")
    gmail_service = GmailService()
    
    print("[AUTH] Authenticating Google Sheets Service...")
    sheets_service = SheetsService(gmail_service.creds)

    print("[AI] Initializing Gemini AI Agent...")
    agent = AIAgent()

    run_once = "--once" in sys.argv
    max_emails = 5 if run_once else 10

    print("[OK] Active & Listening for new emails...", flush=True)
    if run_once:
        print(f"[MODE] Single execution run (--once, max {max_emails} emails)", flush=True)
    else:
        print(f"[OK] Polling interval: {config.POLL_INTERVAL_SECONDS} seconds.\n", flush=True)

    try:
        while True:
            print(f"[{datetime.now().strftime('%H:%M:%S')}] Checking inbox for unread emails...", flush=True)
            emails = gmail_service.fetch_unread_emails(max_results=max_emails)

            if not emails:
                print("   No unread emails found.")
            else:
                print(f"[INBOX] Found {len(emails)} unread email(s) to process:\n")

                for idx, email in enumerate(emails, 1):
                    print(f"--------------------------------------------------")
                    print(f"[{idx}/{len(emails)}] Subject: {email['subject']}")
                    print(f"      From: {email['sender']}")

                    # Analyze with Gemini AI
                    decision = agent.analyze_email(email)
                    category = decision.get("category", "FYI")
                    reasoning = decision.get("reasoning", "")
                    
                    print(f"      Category: {category}")
                    print(f"      Reason: {reasoning}")

                    # Skip if AI analysis failed (will retry next run)
                    if category == "_FAILED":
                        print(f"      [SKIP] AI failed - email will be retried next run.")
                        continue

                    # 1. Apply Label
                    gmail_service.apply_label(email["id"], category)
                    print(f"      [LABEL] Applied: {config.LABELS.get(category, category)}")

                    # 2. Handle Invoice Logging
                    if category == "INVOICE" and decision.get("invoice_data"):
                        inv = decision["invoice_data"]
                        vendor = inv.get("vendor") or email["sender"]
                        amount = inv.get("amount") or 0.0
                        currency = inv.get("currency") or "USD"
                        summary = inv.get("summary") or email["snippet"]
                        sheets_service.log_invoice(
                            date_str=email["date"],
                            vendor=vendor,
                            amount=amount,
                            currency=currency,
                            subject=email["subject"],
                            summary=summary
                        )

                    # 3. Handle Draft Reply Creation
                    draft_text = decision.get("draft_reply")
                    if draft_text and category in ["ACTION_REQUIRED", "URGENT"]:
                        gmail_service.create_draft(
                            thread_id=email["thread_id"],
                            to_email=email["sender"],
                            subject=email["subject"],
                            reply_body=draft_text
                        )

                    # 4. Handle Follow-up Tracking
                    if decision.get("should_track_followup"):
                        followup_tracker.add_followup(
                            thread_id=email["thread_id"],
                            recipient=email["sender"],
                            subject=email["subject"]
                        )
                        print(f"      [TRACK] Added to follow-up tracker.")

                    # Rate limit: wait 20s between emails (free tier safety)
                    if idx < len(emails):
                        print(f"      [WAIT] Pausing 20s for rate limit...", flush=True)
                        time.sleep(20)

            # Check Overdue Follow-ups
            overdue = followup_tracker.get_overdue_followups()
            if overdue:
                print("\n[WARNING] OVERDUE FOLLOW-UPS DETECTED:")
                for item in overdue:
                    print(f"   - Subject: '{item['subject']}' to {item['recipient']} ({item['days_ago']} days ago)")

            if run_once:
                print("\n[DONE] Single run finished (--once). Exiting cleanly.")
                break

            print(f"\n[SLEEP] Waiting {config.POLL_INTERVAL_SECONDS} seconds...\n")
            time.sleep(config.POLL_INTERVAL_SECONDS)

    except KeyboardInterrupt:
        print("\n[STOP] Smart Inbox Agent stopped safely.")

if __name__ == "__main__":
    main()
