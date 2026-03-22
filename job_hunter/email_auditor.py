import imaplib
import email
import sys
from email.header import decode_header

# Credentials
GMAIL_USER = "khaparde.abhishek@gmail.com"
GMAIL_PASS = 'ueue jfug hvoi vdip'

def check_inbox(folder='"[Gmail]/Sent Mail"', search_criteria='ALL', limit=5):
    try:
        # Connect to Gmail's IMAP server
        mail = imaplib.IMAP4_SSL('imap.gmail.com')
        mail.login(GMAIL_USER, GMAIL_PASS)
        
        status, messages = mail.select(folder)
        if status != "OK":
            print(f"❌ Could not select folder: {folder}")
            return

        status, response = mail.search(None, search_criteria)
        if status != "OK":
            print("❌ Search failed.")
            return

        msg_ids = response[0].split()
        print(f"📊 Found {len(msg_ids)} messages in {folder}. Checking latest {limit}...")

        # Get latest messages
        latest_ids = msg_ids[-limit:]
        
        results = []
        for msg_id in reversed(latest_ids):
            status, msg_data = mail.fetch(msg_id, '(RFC822)')
            for response_part in msg_data:
                if isinstance(response_part, tuple):
                    msg = email.message_from_bytes(response_part[1])
                    
                    # Decode Subject
                    subject, encoding = decode_header(msg["Subject"])[0]
                    if isinstance(subject, bytes):
                        subject = subject.decode(encoding if encoding else 'utf-8')
                        
                    to_email = msg.get("To", "Unknown")
                    date = msg.get("Date", "Unknown")
                    
                    # Check for attachments (like PDF)
                    has_pdf = False
                    body = ""
                    if msg.is_multipart():
                        for part in msg.walk():
                            content_type = part.get_content_type()
                            content_disposition = str(part.get("Content-Disposition"))
                            
                            if "attachment" in content_disposition:
                                filename = part.get_filename()
                                if filename and filename.lower().endswith('.pdf'):
                                    has_pdf = True
                            elif content_type == "text/plain" and not body:
                                try:
                                    body = part.get_payload(decode=True).decode()
                                except:
                                    pass
                    else:
                        body = msg.get_payload(decode=True).decode()
                        
                    results.append({
                        "Date": date,
                        "To": to_email,
                        "Subject": subject,
                        "Has_PDF": has_pdf,
                        "Body_Preview": body[:100].replace('\n', ' ') if body else "No text body"
                    })
                    
        mail.close()
        mail.logout()
        return results
        
    except Exception as e:
        print(f"❌ IMAP Error: {e}")
        return None

if __name__ == "__main__":
    print("--- 📨 SENT ITEMS AUDIT ---")
    sent = check_inbox('"[Gmail]/Sent Mail"', 'ALL', 5)
    if sent:
        for m in sent:
            print(f"\n[{m['Date']}] To: {m['To']}")
            print(f"Subject: {m['Subject']}")
            print(f"Attachment: {'✅ PDF Present' if m['Has_PDF'] else '❌ No PDF'}")
            print(f"Content: {m['Body_Preview']}...")
            
    print("\n--- 🛑 BOUNCE/DELIVERY FAILURE AUDIT ---")
    # Search Inbox for delivery failures
    bounces = check_inbox('INBOX', '(SUBJECT "Delivery Status Notification")', 3)
    if bounces:
        for b in bounces:
            print(f"\n⚠️ BOUNCE RECEIVED: {b['Date']}")
            print(f"Details: {b['Body_Preview']}...")
