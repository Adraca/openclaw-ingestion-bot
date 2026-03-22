import os
import imaplib
import email
from email.header import decode_header
from dotenv import load_dotenv

# Load credentials
load_dotenv('/home/abhishek/Ventures/smtp_test.env')
GMAIL_USER = os.getenv('GMAIL_USER')
GMAIL_APP_PASS = os.getenv('GMAIL_APP_PASSWORD').replace(' ', '')

def check_folder(folder_name):
    print(f"\n📂 Checking folder: {folder_name}")
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(GMAIL_USER, GMAIL_APP_PASS)
        
        # List folders to find the correct Sent name
        if folder_name.lower() == "sent":
            status, folders = mail.list()
            for f in folders:
                f_str = f.decode()
                if "sent" in f_str.lower():
                    folder_name = f_str.split(' "/" ')[-1].strip('"')
                    break

        mail.select(folder_name)
        
        status, messages = mail.search(None, 'ALL')
        mail_ids = messages[0].split()
        print(f"🔍 Total emails in {folder_name}: {len(mail_ids)}")
        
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
                    
                    sender = msg.get("From")
                    date = msg.get("Date")
                    print(f"📅 [{date}] | From: {sender} | Subject: {subject}")
        
        mail.logout()
    except Exception as e:
        print(f"❌ Error checking {folder_name}: {e}")

if __name__ == "__main__":
    check_folder("INBOX")
    check_folder("sent")
