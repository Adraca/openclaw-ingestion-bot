from email_validator import validate_email_robust
import smtplib
import os
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.mime.application import MIMEApplication

# Credentials found from vault
GMAIL_USER = "khaparde.abhishek@gmail.com"
GMAIL_PASS = 'ueue jfug hvoi vdip'

def send_application_email(to_email, subject, body, attachment_path=None):
    if not to_email or "@" not in to_email:
        print(f"⚠️ Invalid target email: {to_email}")
        return False

    if not validate_email_robust(to_email): return False
    print(f"📧 Preparing to send email to {to_email}...")
    
    msg = MIMEMultipart()
    msg['From'] = GMAIL_USER
    msg['To'] = to_email
    msg['Subject'] = subject
    
    msg.attach(MIMEText(body, 'plain'))
    
    if attachment_path and os.path.exists(attachment_path):
        with open(attachment_path, "rb") as f:
            part = MIMEApplication(f.read(), Name=os.path.basename(attachment_path))
            part['Content-Disposition'] = f'attachment; filename="{os.path.basename(attachment_path)}"'
            msg.attach(part)
            
    try:
        # Use Gmail's SMTP server
        server = smtplib.SMTP_SSL('smtp.gmail.com', 465)
        server.login(GMAIL_USER, GMAIL_PASS)
        server.send_message(msg)
        server.quit()
        print(f"✅ Email successfully sent to {to_email}!")
        return True
    except Exception as e:
        print(f"❌ SMTP Error: {e}")
        # Check if App Password is required
        if "Application-specific password" in str(e):
            print("⚠️ Gmail requires an App Password. Please generate one at: https://myaccount.google.com/apppasswords")
        return False

if __name__ == "__main__":
    # Test send (Self)
    # send_application_email(GMAIL_USER, "Supernova Email Test", "Testing the automated SMTP dispatcher.")
    pass
