import imaplib
import re
import logging
from datetime import datetime, timezone
from typing import List, Optional
import mailparser
from bs4 import BeautifulSoup


class EmailClientException(Exception):
    pass


class ClientDisconnectedException(Exception):
    pass


class BaseEmailClient:
    def __init__(self, host, username, password, port=993):
        self.host = host
        self.username = username
        self.password = password
        self.port = port
        self.connection: Optional[imaplib.IMAP4_SSL] = None

        self.log = logging.getLogger(__name__)
        if not self.log.handlers:
            handler = logging.StreamHandler()
            handler.setFormatter(logging.Formatter("[%(levelname)s] %(message)s"))
            self.log.addHandler(handler)
            self.log.setLevel(logging.INFO)

    # ==============================
    # Connection
    # ==============================
    def connect(self):
        try:
            self.connection = imaplib.IMAP4_SSL(self.host, self.port)
            self.connection.login(self.username, self.password)
            self.connection.select("INBOX")
        except Exception as e:
            raise EmailClientException(f"IMAP connection failed: {e}")

    def disconnect(self):
        if self.connection:
            try:
                self.connection.logout()
            except Exception:
                pass
            self.connection = None

    # ==============================
    # Search
    # ==============================
    def search_emails_today(self, sender: str, subject_keyword: str) -> List[str]:
        """Search today's emails by sender and subject keyword."""
        try:
            today = datetime.now(timezone.utc).strftime("%d-%b-%Y")
            criteria = f'(FROM "{sender}" SUBJECT "{subject_keyword}" SINCE {today})'
            status, data = self.connection.uid("search", None, criteria)
            if status == "OK":
                return [uid.decode("utf-8") for uid in data[0].split()]
            return []
        except Exception as e:
            self.log.error(f"IMAP search error: {e}")
            return []

    def fetch_latest_emails(self, uids: List[str], limit: int = 10) -> List[mailparser.MailParser]:
        """Fetch latest few emails."""
        if not uids:
            return []
        uids = uids[-limit:]
        mails = []
        for uid in uids:
            try:
                status, data = self.connection.uid("fetch", uid, "(RFC822)")
                if status == "OK" and data and data[0]:
                    mail = mailparser.parse_from_bytes(data[0][1])
                    mails.append(mail)
            except Exception as e:
                self.log.warning(f"Failed to fetch UID {uid}: {e}")
        return mails

    # ==============================
    # Extract
    # ==============================
    def extract_instagram_code(self, mail) -> Optional[str]:
        """Extract 6-digit Instagram verification code."""
        body = mail.body or ""
        if not body and mail.text_html:
            try:
                soup = BeautifulSoup(mail.text_html, "html.parser")
                body = soup.get_text(separator=" ")
            except Exception:
                body = mail.text_html or ""

        match = re.search(r"\b(\d{6})\b", body)
        return match.group(1) if match else None

    # ==============================
    # Main Logic
    # ==============================
    def get_today_latest_code(self, sender: str, subject_keyword: str) -> Optional[str]:
        """Return the latest Instagram code for today and current hour."""
        uids = self.search_emails_today(sender, subject_keyword)
        mails = self.fetch_latest_emails(uids, limit=15)

        today = datetime.now(timezone.utc).date()
        current_hour = datetime.now(timezone.utc).hour
        latest = None

        for mail in mails:
            if not mail.date:
                continue
            mail_date = mail.date
            if mail_date.date() == today and abs(mail_date.hour - current_hour) <= 1:
                code = self.extract_instagram_code(mail)
                if code:
                    if not latest or mail_date > latest[0]:
                        latest = (mail_date, code)

        return latest[1] if latest else None


# ==============================
# ✅ Simple Function (No Hardcode)
# ==============================

def get_instagram_verification_code(
    host: str,
    username: str,
    password: str,
    port: int = 993,
    sender: str = "security@mail.instagram.com",
    subject_keyword: str = "Verify your account"
) -> Optional[str]:
    """
    Fetches the latest Instagram 6-digit code for the current day and hour.
    Returns the code (string) or None if not found.
    """
    client = BaseEmailClient(host, username, password, port)

    try:
        client.connect()
        code = client.get_today_latest_code(sender, subject_keyword)
        return code
    finally:
        client.disconnect()

 