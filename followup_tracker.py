import json
from datetime import datetime, timedelta
import config

def _load_followups():
    if not config.FOLLOWUPS_FILE.exists():
        return {}
    try:
        with open(config.FOLLOWUPS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}

def _save_followups(data):
    config.DATA_DIR.mkdir(exist_ok=True)
    with open(config.FOLLOWUPS_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def add_followup(thread_id, recipient, subject):
    """Tracks an outbound email thread for follow-up."""
    data = _load_followups()
    data[thread_id] = {
        "recipient": recipient,
        "subject": subject,
        "sent_at": datetime.now().isoformat(),
        "status": "pending"
    }
    _save_followups(data)

def mark_replied(thread_id):
    """Removes thread from follow-up tracking once replied."""
    data = _load_followups()
    if thread_id in data:
        data[thread_id]["status"] = "replied"
        _save_followups(data)

def get_overdue_followups(days=config.FOLLOWUP_CHECK_DAYS):
    """Returns a list of threads where N days have passed without a reply."""
    data = _load_followups()
    overdue = []
    now = datetime.now()
    threshold = now - timedelta(days=days)

    for thread_id, item in data.items():
        if item.get("status") == "pending":
            sent_at = datetime.fromisoformat(item["sent_at"])
            if sent_at <= threshold:
                overdue.append({
                    "thread_id": thread_id,
                    "recipient": item["recipient"],
                    "subject": item["subject"],
                    "days_ago": (now - sent_at).days
                })
    return overdue
