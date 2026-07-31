# 🤖 Smart Inbox & Communication AI Agent

> An autonomous, serverless **Agentic AI** email assistant built with **Python**, **Gemini 2.0 Flash**, **Gmail API**, and **Google Sheets API**. Runs 24/7 in the cloud for **100% FREE** via GitHub Actions.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/Python-3.12-blue.svg)
![AI Engine](https://img.shields.io/badge/AI%20Engine-Gemini%202.0%20Flash-orange.svg)
![Cloud](https://img.shields.io/badge/Cloud-GitHub%20Actions-black.svg)
![Database](https://img.shields.io/badge/Database-Zero%20DB%20(Serverless)-green.svg)

---

## ⚡ What it Does

- 🏷️ **Smart Categorization**: Automatically classifies incoming emails into `⚡ Urgent`, `📋 Action Required`, `📄 Invoice/Receipt`, `📰 Newsletter`, `👤 Personal`, and `ℹ️ FYI` using Gemini AI.
- 📊 **Automated Bookkeeping**: Detects invoices and receipts, extracts vendor details, amounts, currencies, and dates, and logs them into a **Google Sheet** automatically.
- ✍️ **AI Reply Drafting**: Writes contextual, professional response drafts directly into your **Gmail Drafts folder** for one-click approval.
- ⏳ **Follow-up Tracker**: Monitors outbound emails awaiting a reply and alerts you if overdue (JSON-backed state, no DB required).
- ☁️ **24/7 Cloud Cron**: Deployed serverless on **GitHub Actions** running every 15 minutes without needing a local server or laptop turned on.

---

## 🏗️ System Architecture

```
                                    ┌───────────────────────┐
                                    │    Incoming Emails    │
                                    └───────────┬───────────┘
                                                │
                                                ▼
                                    ┌───────────────────────┐
                                    │      Gmail API        │
                                    └───────────┬───────────┘
                                                │
                                                ▼
┌──────────────────────┐            ┌───────────────────────┐
│ System Prompts &     │ ─────────> │   Gemini 2.0 Flash    │
│ Function Calling     │            │    AI Classifier      │
└──────────────────────┘            └───────────┬───────────┘
                                                │
                                 ┌──────────────┼──────────────┐
                                 │              │              │
                                 ▼              ▼              ▼
                          ┌────────────┐ ┌────────────┐ ┌────────────┐
                          │   Gmail    │ │   Google   │ │   Gmail    │
                          │   Labels   │ │   Sheets   │ │   Drafts   │
                          └────────────┘ └────────────┘ └────────────┘
```

---

## 🛠️ Tech Stack

- **Core**: Python 3.12
- **AI Brain**: Google Gemini 2.0 Flash (`google-genai` SDK)
- **Email Service**: Google Gmail API (`google-api-python-client`)
- **Bookkeeping**: Google Sheets API
- **Deployment**: GitHub Actions (Scheduled Cron)

---

## 🚀 Quick Setup & Installation

### 1. Clone Repository
```bash
git clone https://github.com/Aamirrangrez/smart-email-agent.git
cd smart-email-agent
```

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file:
```env
GEMINI_API_KEY=your_gemini_api_key
GOOGLE_SHEET_NAME=Smart Inbox Expenses
POLL_INTERVAL_SECONDS=300
FOLLOWUP_CHECK_DAYS=3
```

### 4. Run Locally
```bash
python main.py
```

---

## ☁️ 24/7 Serverless Cloud Deployment

This project uses **GitHub Actions** to run autonomously every 15 minutes at zero cost.

### GitHub Repository Secrets Required:
1. `GEMINI_API_KEY`: Your Gemini AI API Key
2. `CREDENTIALS_JSON`: Contents of `credentials.json`
3. `TOKEN_JSON`: Contents of `token.json`
4. `SHEET_ID_JSON`: Spreadsheet ID mapping JSON

---

## 📄 License

Distributed under the MIT License. See `LICENSE` for more information.
