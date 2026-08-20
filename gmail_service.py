import os
import base64
from email.mime.text import MIMEText
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
import config

class GmailService:
    def __init__(self):
        self.creds = self._authenticate()
        self.service = build("gmail", "v1", credentials=self.creds)
        self.label_ids = self._ensure_labels_exist()

    def _authenticate(self):
        creds = None
        if config.TOKEN_PATH.exists():
            creds = Credentials.from_authorized_user_file(str(config.TOKEN_PATH), config.SCOPES)
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                try:
                    creds.refresh(Request())
                except Exception as e:
                    print(f"[AUTH WARNING] Refresh token expired/revoked ({e}). Requesting new authorization...")
                    creds = None

            if not creds:
                flow = InstalledAppFlow.from_client_secrets_file(
                    str(config.CREDENTIALS_PATH), config.SCOPES
                )
                creds = flow.run_local_server(port=0)

            with open(config.TOKEN_PATH, "w") as token:
                token.write(creds.to_json())
        return creds

    def _ensure_labels_exist(self):
        """Fetches existing labels and creates missing custom ones."""
        results = self.service.users().labels().list(userId="me").execute()
        existing_labels = {l["name"]: l["id"] for l in results.get("labels", [])}
        
        label_id_map = {}
        for key, name in config.LABELS.items():
            if name in existing_labels:
                label_id_map[key] = existing_labels[name]
            else:
                print(f"Creating label: {name}")
                label_object = {
                    "name": name,
                    "labelListVisibility": "labelShow",
                    "messageListVisibility": "show"
                }
                created = self.service.users().labels().create(userId="me", body=label_object).execute()
                label_id_map[key] = created["id"]
        return label_id_map

    def fetch_unread_emails(self, max_results=10):
        """Fetches unread emails from Inbox."""
        query = "is:unread in:inbox"
        results = self.service.users().messages().list(userId="me", q=query, maxResults=max_results).execute()
        messages = results.get("messages", [])
        
        email_list = []
        for msg_meta in messages:
            msg = self.service.users().messages().get(userId="me", id=msg_meta["id"], format="full").execute()
            payload = msg.get("payload", {})
            headers = {h["name"].lower(): h["value"] for h in payload.get("headers", [])}
            
            # Decode body
            body = ""
            if "parts" in payload:
                for part in payload["parts"]:
                    if part.get("mimeType") == "text/plain" and "data" in part.get("body", {}):
                        body = base64.urlsafe_b64decode(part["body"]["data"]).decode("utf-8", errors="ignore")
                        break
            elif "body" in payload and "data" in payload["body"]:
                body = base64.urlsafe_b64decode(payload["body"]["data"]).decode("utf-8", errors="ignore")
                
            email_list.append({
                "id": msg["id"],
                "thread_id": msg["threadId"],
                "subject": headers.get("subject", "No Subject"),
                "sender": headers.get("from", "Unknown"),
                "date": headers.get("date", ""),
                "snippet": msg.get("snippet", ""),
                "body": body[:3000] # Limit size for LLM context
            })
        return email_list

    def apply_label(self, message_id, label_key, max_retries=3):
        """Applies a custom label and marks email as read, with network retry."""
        if label_key not in self.label_ids:
            return
        label_id = self.label_ids[label_key]
        body = {
            "addLabelIds": [label_id],
            "removeLabelIds": ["UNREAD"]
        }
        for attempt in range(max_retries):
            try:
                self.service.users().messages().modify(userId="me", id=message_id, body=body).execute()
                return
            except Exception as e:
                if attempt == max_retries - 1:
                    print(f"      [ERROR] Could not apply label: {e}")
                else:
                    time.sleep(2)

    def create_draft(self, thread_id, to_email, subject, reply_body):
        """Creates a draft response in Gmail."""
        message = MIMEText(reply_body)
        message["to"] = to_email
        message["subject"] = f"Re: {subject}" if not subject.startswith("Re:") else subject
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode("utf-8")
        
        draft_body = {
            "message": {
                "threadId": thread_id,
                "raw": raw_message
            }
        }
        draft = self.service.users().drafts().create(userId="me", body=draft_body).execute()
        print(f" Created Gmail draft response for {to_email}")
        return draft
