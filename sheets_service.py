from googleapiclient.discovery import build

class SheetsService:
    def __init__(self, creds, sheet_name="Smart Inbox Expenses"):
        self.creds = creds
        self.service = build("sheets", "v4", credentials=creds)
        self.sheet_name = sheet_name
        self.spreadsheet_id = self._get_or_create_sheet()

    def _get_or_create_sheet(self):
        """Creates a new spreadsheet with headers if none exists, or loads existing one."""
        import json
        from pathlib import Path
        import config

        # Check if we already saved a sheet ID locally
        sheet_id_file = config.DATA_DIR / "sheet_id.json"
        if sheet_id_file.exists():
            with open(sheet_id_file, "r") as f:
                data = json.load(f)
                sheet_id = data.get("spreadsheet_id")
                if sheet_id:
                    print(f"  Using existing Google Sheet: {sheet_id}")
                    return sheet_id

        # Create a brand new spreadsheet
        print(f"  Creating new Google Sheet: '{self.sheet_name}'...")
        spreadsheet_body = {
            "properties": {"title": self.sheet_name},
            "sheets": [{
                "properties": {"title": "Expenses"},
                "data": [{
                    "startRow": 0,
                    "startColumn": 0,
                    "rowData": [{
                        "values": [
                            {"userEnteredValue": {"stringValue": h}}
                            for h in ["Date", "Vendor/Sender", "Amount", "Currency", "Email Subject", "Summary"]
                        ]
                    }]
                }]
            }]
        }
        result = self.service.spreadsheets().create(body=spreadsheet_body).execute()
        spreadsheet_id = result["spreadsheetId"]
        spreadsheet_url = result["spreadsheetUrl"]

        # Save the ID locally so we reuse it next time
        config.DATA_DIR.mkdir(exist_ok=True)
        with open(sheet_id_file, "w") as f:
            json.dump({"spreadsheet_id": spreadsheet_id, "url": spreadsheet_url}, f, indent=2)

        print(f"  [OK] Google Sheet created!")
        print(f"  [LINK] Open it here: {spreadsheet_url}")
        return spreadsheet_id

    def log_invoice(self, date_str, vendor, amount, currency, subject, summary):
        """Appends a new row to the Google Sheet."""
        try:
            row = [[str(date_str), str(vendor), str(amount), str(currency), str(subject), str(summary)]]
            body = {"values": row}
            self.service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range="Expenses!A:F",
                valueInputOption="USER_ENTERED",
                insertDataOption="INSERT_ROWS",
                body=body
            ).execute()
            print(f"  [SHEET] Logged invoice: {vendor} - {currency} {amount}")
            return True
        except Exception as e:
            print(f"  [ERROR] Error logging to Google Sheet: {e}")
            return False
