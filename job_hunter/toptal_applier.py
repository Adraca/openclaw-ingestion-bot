import os
import time
import json
from playwright.sync_api import sync_playwright
from playwright_stealth import stealth

# Path to the elite profiles generated earlier
PROFILE_PATH = "/home/abhishek/Ventures/OpenClaw/job_hunter/data/elite_profiles.md"
AUTH_FILE = "/home/abhishek/Ventures/OpenClaw/job_hunter/.auth/linkedin.json" # Toptal often allows LinkedIn auth

def apply_to_toptal():
    if not os.path.exists(PROFILE_PATH):
        print("❌ Elite profiles not found. Run elite_profile_agent.py first.")
        return

    with open(PROFILE_PATH, "r") as f:
        profile_text = f.read()

    # Extract Bio and Pitch (simplified extraction)
    bio = profile_text.split("---BIO---")[1].split("---PITCH---")[0].strip()
    pitch = profile_text.split("---PITCH---")[1].split("---SUCCESS STORIES---")[0].strip()

    print("🚀 Launching Toptal Application Agent...")
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context()
        page = context.new_page()
        stealth(page)

        # 1. Start Application
        page.goto("https://www.toptal.com/resume/apply")
        time.sleep(5)

        try:
            # Fill out basic info (mapping to your profile)
            # Note: Selectors here are representative and will be refined during live execution
            print("📝 Filling out initial screening details...")
            
            # Example flow: Toptal often asks for a LinkedIn URL or Resume upload first
            # We will use your LinkedIn URL from the base_cv.md
            linkedin_url = "https://www.linkedin.com/in/abhishek-khaparde/"
            
            # Look for common application fields
            if page.locator("input[name='full_name']").is_visible():
                page.fill("input[name='full_name']", "Abhishek Khaparde")
                page.fill("input[name='email']", "khaparde.abhishek@gmail.com")
            
            # Inject the high-impact Bio into the 'About' or 'Summary' section
            summary_box = page.locator("textarea[name='summary'], textarea#about")
            if summary_box.count() > 0:
                print("🖋️ Injecting Elite Bio...")
                summary_box.fill(bio)

            # Inject the technical pitch
            pitch_box = page.locator("textarea[name='pitch']")
            if pitch_box.count() > 0:
                pitch_box.fill(pitch)

            print("✅ Initial screening fields prepared.")
            # Note: We stop here for safety in the initial version to verify selectors
            print("🛑 DRY RUN: Automated submission ready for live verification.")
            
        except Exception as e:
            print(f"❌ Error during Toptal application: {e}")
        finally:
            browser.close()

if __name__ == "__main__":
    apply_to_toptal()
