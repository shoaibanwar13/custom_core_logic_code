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
            self.log.info("Connected to IMAP and selected INBOX")
        except Exception as e:
            raise EmailClientException(f"IMAP connection failed: {e}")

    def disconnect(self):
        if self.connection:
            try:
                self.connection.logout()
                self.log.info("Disconnected from IMAP")
            except Exception:
                pass
            self.connection = None

    # ==============================
    # Search
    # ==============================
    def search_emails_today(self, sender: Optional[str] = None, subject_keyword: Optional[str] = None,
                            to_email: Optional[str] = None) -> List[str]:
        """
        Search today's emails by sender OR recipient and subject keyword.
        Tries a strict search first (with TO if provided), falls back to less strict search if no results.
        """
        try:
            today = datetime.now(timezone.utc).strftime("%d-%b-%Y")
            criteria_parts = []
            if sender:
                criteria_parts.append(f'FROM "{sender}"')
            if to_email:
                criteria_parts.append(f'TO "{to_email}"')
            if subject_keyword:
                criteria_parts.append(f'SUBJECT "{subject_keyword}"')
            criteria_parts.append(f'SINCE {today}')
            criteria = "(" + " ".join(criteria_parts) + ")"

            status, data = self.connection.uid("search", None, criteria)
            if status == "OK" and data and data[0]:
                uids = [uid.decode("utf-8") for uid in data[0].split()]
                self.log.info(f"Found {len(uids)} UIDs with criteria: {criteria}")
                return uids

            # Fallback: broader search (search only by TO or SUBJECT or FROM since today)
            self.log.info("Strict search returned no results — trying fallback searches")
            fallbacks = []
            if to_email:
                fallbacks.append(f'(TO "{to_email}" SINCE {today})')
            if sender:
                fallbacks.append(f'(FROM "{sender}" SINCE {today})')
            if subject_keyword:
                fallbacks.append(f'(SUBJECT "{subject_keyword}" SINCE {today})')

            for fb in fallbacks:
                status, data = self.connection.uid("search", None, fb)
                if status == "OK" and data and data[0]:
                    uids = [uid.decode("utf-8") for uid in data[0].split()]
                    self.log.info(f"Found {len(uids)} UIDs with fallback: {fb}")
                    return uids

            return []
        except Exception as e:
            self.log.error(f"IMAP search error: {e}")
            return []

    def fetch_latest_emails(self, uids: List[str], limit: int = 15) -> List[mailparser.MailParser]:
        """Fetch latest few emails by UID (keeps newest UIDs last)."""
        if not uids:
            return []
        # Ensure uids are sorted numerically then take last `limit`
        try:
            uids_sorted = sorted(uids, key=lambda x: int(x))
        except Exception:
            uids_sorted = uids
        uids_to_fetch = uids_sorted[-limit:]
        mails = []
        for uid in uids_to_fetch:
            try:
                status, data = self.connection.uid("fetch", uid, "(RFC822)")
                if status == "OK" and data and data[0] and isinstance(data[0], tuple):
                    mail = mailparser.parse_from_bytes(data[0][1])
                    mails.append(mail)
            except Exception as e:
                self.log.warning(f"Failed to fetch UID {uid}: {e}")
        self.log.info(f"Fetched {len(mails)} mails")
        return mails

    # ==============================
    # Extract
    # ==============================
    def extract_instagram_code(self, mail) -> Optional[str]:
        """Extract 6-digit Instagram verification code from mail body or html."""
        body = ""
        try:
            # mail.body may be None; try plain text first
            body = (mail.body or "") + " "
            # if html exists, extract visible text
            if getattr(mail, "text_html", None):
                try:
                    soup = BeautifulSoup(mail.text_html, "html.parser")
                    body += soup.get_text(separator=" ")
                except Exception:
                    body += str(mail.text_html or "")
            # find 6-digit code
            match = re.search(r"\b(\d{6})\b", body)
            if match:
                return match.group(1)
        except Exception as e:
            self.log.warning(f"Error extracting code from mail: {e}")
        return None

    # ==============================
    # Main Logic
    # ==============================
    def get_today_latest_code(self, sender: Optional[str] = None,
                              subject_keyword: Optional[str] = None,
                              to_email: Optional[str] = None,
                              hour_window: int = 2) -> Optional[str]:
        """
        Return the latest Instagram code for today and within hour_window of the current hour.
        - sender: filter by FROM address (optional)
        - subject_keyword: filter messages containing this in subject (optional)
        - to_email: filter by recipient address (the 'To' field) (optional)
        - hour_window: how many hours difference to accept (default 2)
        """
        uids = self.search_emails_today(sender=sender, subject_keyword=subject_keyword, to_email=to_email)
        mails = self.fetch_latest_emails(uids, limit=30)

        today = datetime.now(timezone.utc).date()
        current_hour = datetime.now(timezone.utc).hour
        latest = None

        for mail in mails:
            # mail.date is usually a datetime; mail.date_parsed may also exist
            mail_date = getattr(mail, "date", None) or getattr(mail, "date_parsed", None)
            if not mail_date:
                continue
            # normalize timezone if naive
            if mail_date.tzinfo is None:
                mail_date = mail_date.replace(tzinfo=timezone.utc)
            if mail_date.date() == today and abs(mail_date.hour - current_hour) <= hour_window:
                code = self.extract_instagram_code(mail)
                if code:
                    if not latest or mail_date > latest[0]:
                        latest = (mail_date, code)

        if latest:
            self.log.info(f"Found code: {latest[1]} at {latest[0].isoformat()}")
            return latest[1]
        self.log.info("No code found for today within time window")
        return None


# ==============================
# ✅ Public helper function
# ==============================
def get_instagram_verification_code(
    host: str,
    username: str,
    password: str,
    port: int = 993,
    sender: Optional[str] = "support@rumble.com",
    subject_keyword: Optional[str] = "Please confirm your email address",
    to_email: Optional[str] = None
) -> Optional[str]:
    """
    Fetches the latest Instagram 6-digit code for the current day within a time window.
    Use `to_email` to search by the recipient (the 'To' header).
    """
    client = BaseEmailClient(host, username, password, port)

    try:
        client.connect()
        code = client.get_today_latest_code(sender=sender, subject_keyword=subject_keyword, to_email=to_email)
        return code
    finally:
        client.disconnect()


# ===== Example usage =====
if __name__ == "__main__":
    # Replace these with your real mail server credentials
    host = "mail.privateemail.com"
    username = "noreply@datatrader.space"
    password = "robocop@123"
    
 

    # We will search for emails addressed TO softapextechnologies@gmail.com
    to_email = "7281.tina@datatrader.space"

    code = get_instagram_verification_code(
        host=host,
        username=username,
        password=password,
        sender="support@rumble.com",   # optional - can be None
        subject_keyword="Please confirm your email address",   # use a phrase from Instagram email subject
        to_email=to_email
    )

    if code:
        print(f"Instagram verification code: {code}")
    else:
        print("No code found.")
