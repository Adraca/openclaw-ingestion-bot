import os
import time
import json
import asyncio
from playwright.sync_api import sync_playwright
import imaplib
import email
from email.header import decode_header
from dotenv import load_dotenv

# Configuration
load_dotenv('/home/abhishek/Ventures/smtp_test.env')
GMAIL_USER = os.getenv('GMAIL_USER')
GMAIL_APP_PASS = os.getenv('GMAIL_APP_PASSWORD').replace(' ', '')
SCREENSHOT_DIR = "/home/abhishek/Pictures/Screenshots"

if not os.path.exists(SCREENSHOT_DIR):
    os.makedirs(SCREENSHOT_DIR)

def check_gmail_imap():
    print(f"📊 Checking Gmail IMAP for {GMAIL_USER}...")
    try:
        mail = imaplib.IMAP4_SSL("imap.gmail.com")
        mail.login(GMAIL_USER, GMAIL_APP_PASS)
        mail.select("inbox")
        
        # Search for recent bounce backs
        status, messages = mail.search(None, '(SUBJECT "Address not found")')
        mail_ids = messages[0].split()
        print(f"🔍 Found {len(mail_ids)} 'Address not found' emails.")
        
        # Get the last 5
        recent_ids = mail_ids[-5:]
        for m_id in recent_ids:
            status, data = mail.fetch(m_id, "(RFC822)")
            for response_part in data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    subject, encoding = decode_header(msg["Subject"])[0]
                    if isinstance(subject, bytes):
                        subject = subject.decode(encoding if encoding else "utf-8")
                    date = msg["Date"]
                    print(f"📅 [{date}] Subject: {subject}")
        
        mail.logout()
    except Exception as e:
        print(f"❌ IMAP Error: {e}")

def capture_gmail_screenshots():
    print("🌐 Attempting to capture Gmail screenshots via Playwright...")
    user_data_dir = "/home/abhishek/.config/google-chrome"
    
    with sync_playwright() as p:
        try:
            # We use a copy of the profile to avoid locks if Chrome is open
            # But here we just try to launch it. If it fails, we'll know.
            browser = p.chromium.launch(headless=True)
            # Since we can't easily use the full profile without potential locks or privacy issues,
            # we'll try to just go to Gmail and see the state.
            context = browser.new_context(viewport={'width': 1280, 'height': 800})
            page = context.new_page()
            
            print("🚀 Navigating to Gmail...")
            page.goto("https://mail.google.com/mail/u/0/#inbox", wait_until="networkidle")
            time.sleep(10) # Wait for potential redirect or login screen
            
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            inbox_path = os.path.join(SCREENSHOT_DIR, f"Gmail_Inbox_Diagnostic_{timestamp}.png")
            page.screenshot(path=inbox_path)
            print(f"📸 Inbox screenshot saved to {inbox_path}")
            
            print("🚀 Navigating to Sent...")
            page.goto("https://mail.google.com/mail/u/0/#sent", wait_until="networkidle")
            time.sleep(5)
            sent_path = os.path.join(SCREENSHOT_DIR, f"Gmail_Sent_Diagnostic_{timestamp}.png")
            page.screenshot(path=sent_path)
            print(f"📸 Sent screenshot saved to {sent_path}")
            
            browser.close()
        except Exception as e:
            print(f"❌ Playwright Error: {e}")

if __name__ == "__main__":
    check_gmail_imap()
    capture_gmail_screenshots()
