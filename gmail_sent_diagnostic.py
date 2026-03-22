import os
import imaplib
import email
from email.header import decode_header
from dotenv import load_dotenv

# Load credentials
load_dotenv('/home/abhishek/Ventures/smtp_test.env')
GMAIL_USER = os.getenv('GMAIL_USER')
GMAIL_APP_PASS = os.getenv('GMAIL_APP_PASSWORD').replace(' ', '')

def get_sent_emails():
    print(f"\n📂 Checking Sent Mail for {GMAIL_USER}...")
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(GMAIL_USER, GMAIL_APP_PASS)
        
        # Gmail Sent folder is usually "[Gmail]/Sent Mail"
        mail.select('"[Gmail]/Sent Mail"')
        
        status, messages = mail.search(None, 'ALL')
        mail_ids = messages[0].split()
        print(f"🔍 Total emails in Sent: {len(mail_ids)}")
        
        # Get the last 10
        recent_ids = mail_ids[-10:]
        for m_id in reversed(recent_ids):
            status, data = mail.fetch(m_id, "(RFC822)")
            for response_part in data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    subject, encoding = decode_header(msg["Subject"])[0]
                    if isinstance(subject, bytes):
                        subject = subject.decode(encoding if encoding else "utf-8")
                    
                    to = msg.get("To")
                    date = msg.get("Date")
                    print(f"📅 [{date}] | To: {to} | Subject: {subject}")
        
        mail.logout()
    except Exception as e:
        print(f"❌ Error checking Sent: {e}")

def inspect_failure_body():
    print(f"\n🔍 Inspecting a failure email body...")
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(GMAIL_USER, GMAIL_APP_PASS)
        mail.select("inbox")
        
        status, messages = mail.search(None, '(FROM "mailer-daemon@googlemail.com")')
        mail_ids = messages[0].split()
        
        if mail_ids:
            m_id = mail_ids[-1]
            status, data = mail.fetch(m_id, "(RFC822)")
            for response_part in data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    if msg.is_multipart():
                        for part in msg.walk():
                            content_type = part.get_content_type()
                            if content_type == "text/plain":
                                body = part.get_payload(decode=True).decode()
                                print(f"📄 Body Snippet:\n{body[:500]}...")
                                break
                    else:
                        body = msg.get_payload(decode=True).decode()
                        print(f"📄 Body Snippet:\n{body[:500]}...")
        
        mail.logout()
    except Exception as e:
        print(f"❌ Error inspecting body: {e}")

if __name__ == "__main__":
    get_sent_emails()
    inspect_failure_body()
