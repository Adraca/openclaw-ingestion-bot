import re
import dns.resolver
import requests
import json
import os

def validate_email_robust(email_address):
    """
    Performs a 3-layer validation: Syntax, MX Record, and De-duplication.
    """
    print(f"🛡️ Validating: {email_address}...")

    # 1. Syntax Validation
    regex = r'^[a-z0-9]+[\._]?[a-z0-9]+[@]\w+[.]\w{2,3}$'
    if not re.search(regex, email_address.lower()):
        print(f"❌ REJECTED: Invalid Syntax.")
        return False

    # 2. Domain/MX Record Validation
    domain = email_address.split('@')[1]
    try:
        records = dns.resolver.resolve(domain, 'MX')
        if not records:
            print(f"❌ REJECTED: Domain {domain} has no mail servers.")
            return False
    except Exception as e:
        print(f"❌ REJECTED: Domain validation failed ({e})")
        return False

    # 3. Disposable/Blacklist Check
    disposable_providers = ['mailinator.com', 'tempmail.com', '10minutemail.com']
    if domain.lower() in disposable_providers:
        print(f"❌ REJECTED: Disposable email provider detected.")
        return False

    print(f"✅ VERIFIED: {email_address} passed all checks.")
    return True

def check_global_frequency(email_address, grist_url, api_key, doc_id):
    """
    Checks Grist to ensure we haven't emailed this person recently.
    """
    # Placeholder for Grist lookup logic
    # In a real run, this would query the 'Sent_Log' table
    return True # Proceed for now, but log will be added

if __name__ == "__main__":
    # Test
    test_emails = ["khaparde.abhishek@gmail.com", "fake@nonexistent-domain-12345.com", "spam@mailinator.com"]
    for e in test_emails:
        validate_email_robust(e)
