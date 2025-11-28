import csv
from email_tools import BaseEmailClient  # import your BaseEmailClient

# ---- Connect to mailbox ----
b = BaseEmailClient(
    imap_email_host='mail.privateemail.com',
    imap_email_username='noreply@datatrader.space',
    imap_email_password='robocop@123',   # ⚠️ secure with env vars in real use
    imap_email_port=993
)

try:
    b.connect()

    # ---- Fetch Instagram emails ----
    emails_data = b.get_data_from_emails('FROM "mail.instagram.com"', case="body")

    # ---- Deduplicate by message_id ----
    seen_ids = set()
    unique_emails = []
    for email in emails_data:
        if email["message_id"] not in seen_ids:
            seen_ids.add(email["message_id"])
            unique_emails.append(email)

    emails_data = unique_emails

    # ---- Save to CSV (one row per email, all links in same cell) ----
    with open("instagram_emails.csv", "w", newline="", encoding="utf-8") as f:
        fieldnames = ["message_id", "subject", "date", "from_email", "to_email", "body", "links"]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()

        for email in emails_data:
            writer.writerow({
                "message_id": email["message_id"],
                "subject": email["subject"],
                "date": email["date"],
                "from_email": email["from_email"],
                "to_email": email["to_email"],
                "body": (email["body"] or "")[:500],  # truncate for readability
                "links": " | ".join(email.get("links", []))  # join all links into one column
            })

    print(f"✅ Saved {len(emails_data)} unique emails to instagram_emails.csv")

finally:
    b.disconnect()