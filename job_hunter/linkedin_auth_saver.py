import os
import time
from playwright.sync_api import sync_playwright

AUTH_FILE = ".auth/linkedin.json"

def save_auth_state():
    print("🚀 Launching browser for LinkedIn Authentication...")
    print("👉 Please log in to LinkedIn manually within the browser window.")
    print("👉 Once logged in, close the browser window or wait 60 seconds.")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context()
        page = context.new_page()
        
        page.goto("https://www.linkedin.com/login")
        
        # Give the user up to 60 seconds to log in and pass any 2FA/Captchas
        try:
            # Wait for the main feed element to appear, which indicates a successful login
            page.wait_for_selector("div.feed-identity-module", timeout=60000)
            print("\n✅ Login detected successfully!")
        except Exception as e:
            print("\n⚠️ Could not automatically verify login (timeout or manual close). Proceeding to save state anyway.")
        
        # Wait an extra 2 seconds for cookies to settle
        time.sleep(2)
        
        # Save the authentication state
        context.storage_state(path=AUTH_FILE)
        print(f"🔒 Session saved to {AUTH_FILE}")
        
        browser.close()

if __name__ == "__main__":
    if not os.path.exists(".auth"):
        os.makedirs(".auth")
    save_auth_state()
