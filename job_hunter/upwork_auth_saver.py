import os
import time
from playwright.sync_api import sync_playwright

AUTH_FILE = ".auth/upwork.json"

def save_upwork_auth():
    print("🚀 Launching browser for Upwork Authentication...")
    print("👉 Please log in to Upwork manually within the browser window.")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        page.goto("https://www.upwork.com/ab/account-security/login")
        
        try:
            # Wait for dashboard indicator
            page.wait_for_selector("div.up-card-section", timeout=90000)
            print("\n✅ Upwork Login detected!")
        except Exception as e:
            print("\n⚠️ Manual intervention or timeout. Saving current state.")
        
        time.sleep(2)
        context.storage_state(path=AUTH_FILE)
        print(f"🔒 Upwork Session saved to {AUTH_FILE}")
        browser.close()

if __name__ == "__main__":
    if not os.path.exists(".auth"):
        os.makedirs(".auth")
    save_upwork_auth()
