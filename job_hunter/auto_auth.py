import os
import time
from playwright.sync_api import sync_playwright

# Manual stealth-like settings to avoid simple detection
def apply_stealth(context):
    context.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', {
            get: () => undefined
        });
    """)

# Credentials
LI_USER = "khaparde.abhishek@gmail.com"
LI_PASS = "Anurag03112015!"
UW_USER = "khaparde.abhishek@gmail.com"
UW_PASS = "nagpur"

BACKUP_CODES = [
    "61k4nsfr9s", "6yc070vtwj", "rhjx0e4w64", "bwh4hjq9pj",
    "90wyk0b306", "qdtt1wy08b", "gp6bycd2ta", "2d6cmt6b8k"
]

def auto_login_linkedin(page):
    print("🔐 Attempting LinkedIn login...")
    page.goto("https://www.linkedin.com/login")
    page.fill("#username", LI_USER)
    page.fill("#password", LI_PASS)
    page.click("button[type='submit']")
    time.sleep(5)
    
    if "checkpoint" in page.url:
        print("⚠️ LinkedIn 2FA detected...")
        otp_input = page.locator("input[name='pin'], input#input-otp")
        if otp_input.count() > 0:
            otp_input.fill(BACKUP_CODES[0])
            page.click("button[type='submit']")
            time.sleep(5)
    
    if "feed" in page.url or "identity" in page.url:
        print("✅ LinkedIn Login Successful.")
        return True
    return False

def auto_login_upwork(page):
    print("🔐 Attempting Upwork login...")
    page.goto("https://www.upwork.com/ab/account-security/login")
    time.sleep(5)
    
    try:
        user_field = page.locator("input#login_username")
        if user_field.count() > 0:
            user_field.fill(UW_USER)
            page.click("button#login_password_continue")
            time.sleep(4)
            
        pass_field = page.locator("input#login_password")
        if pass_field.count() > 0:
            pass_field.fill(UW_PASS)
            page.click("button#login_control_continue")
            time.sleep(5)
            print("✅ Upwork Login Successful.")
            return True
    except Exception as e:
        print(f"❌ Upwork login failed: {e}")
    return False

def run_auto_auth():
    if not os.path.exists(".auth"): os.makedirs(".auth")
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        
        # LinkedIn
        context_li = browser.new_context()
        apply_stealth(context_li)
        page_li = context_li.new_page()
        if auto_login_linkedin(page_li):
            context_li.storage_state(path=".auth/linkedin.json")
            print("💾 LinkedIn session saved.")
        
        # Upwork
        context_uw = browser.new_context()
        apply_stealth(context_uw)
        page_uw = context_uw.new_page()
        if auto_login_upwork(page_uw):
            context_uw.storage_state(path=".auth/upwork.json")
            print("💾 Upwork session saved.")
            
        browser.close()

if __name__ == "__main__":
    run_auto_auth()
