import os
import json
import time
import requests
import re
from playwright.sync_api import sync_playwright
from playwright_stealth import stealth_sync
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()

LITELLM_URL = os.getenv("LITELLM_URL", "http://100.111.193.54:4000/v1/chat/completions")
MODEL = os.getenv("LITELLM_MODEL", "gpt-4-turbo")
AUTH_FILE = ".auth/linkedin.json"

def find_emails_for_company(company_name, domain=None):
    """
    Attempts to find contact emails for a company using search and LLM logic.
    """
    print(f"🔍 Searching for leads at {company_name}...")
    
    query = f"{company_name} recruitment hiring email contact"
    if domain:
        query += f" site:{domain}"
    
    emails = set()
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        stealth_sync(page)
        
        # Search on DuckDuckGo/Google
        search_url = f"https://duckduckgo.com/html/?q={company_name}+recruitment+email"
        page.goto(search_url)
        time.sleep(2)
        
        content = page.content()
        # Simple regex for finding emails in the search results
        found = re.findall(r'[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}', content)
        for email in found:
            if not any(provider in email for provider in ['example.com', 'domain.com', 'sentry.io']):
                emails.add(email)
        
        browser.close()
        
    return list(emails)

def analyze_leads(job_description, found_emails):
    """Uses LLM to pick the best email to target."""
    if not found_emails:
        return None
        
    prompt = f"""
    Based on this job description:
    {job_description[:1000]}
    
    And these found email addresses:
    {', '.join(found_emails)}
    
    Identify the single most relevant email for a direct application (e.g., HR, Recruitment, or a specific department).
    If none look relevant, return 'None'.
    Output only the email address or 'None'.
    """
    
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
    }
    
    try:
        resp = requests.post(LITELLM_URL, json=payload, timeout=20)
        email = resp.json()['choices'][0]['message']['content'].strip()
        return email if "@" in email else None
    except:
        return None

if __name__ == "__main__":
    # Test
    leads = find_emails_for_company("Accenture")
    print(f"Found: {leads}")
    best = analyze_leads("We are hiring a Python Engineer", leads)
    print(f"Best: {best}")
