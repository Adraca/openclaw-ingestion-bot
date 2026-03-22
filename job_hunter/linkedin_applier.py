import os
import json
import time
from playwright.sync_api import sync_playwright

AUTH_FILE = ".auth/linkedin.json"
DATA_DIR = "data"
OUTBOX_DIR = "Outbox"

def apply_to_jobs():
    if not os.path.exists(AUTH_FILE):
        print(f"❌ Authentication file {AUTH_FILE} not found. Run linkedin_auth_saver.py first.")
        return

    jobs_file = os.path.join(DATA_DIR, "scraped_jobs.json")
    if not os.path.exists(jobs_file):
        print("❌ No scraped jobs found. Run linkedin_scraper.py first.")
        return

    with open(jobs_file, "r") as f:
        jobs = json.load(f)

    with sync_playwright() as p:
        # Launching visibly so you can monitor the application process (highly recommended for LinkedIn)
        browser = p.chromium.launch(headless=False) 
        context = browser.new_context(storage_state=AUTH_FILE)
        page = context.new_page()

        for job in jobs:
            safe_company = "".join([c if c.isalnum() else "_" for c in job['company']])
            pdf_path = os.path.join(OUTBOX_DIR, f"CV_Abhishek_{safe_company}.pdf")
            
            # Use absolute path for upload
            abs_pdf_path = os.path.abspath(pdf_path)

            print(f"🚀 Navigating to job: {job['title']} at {job['company']}")
            page.goto(job['url'])
            time.sleep(3)

            try:
                # Check for Easy Apply button
                easy_apply_button = page.locator("button.jobs-apply-button")
                if easy_apply_button.count() == 0:
                    print(f"⚠️ Easy Apply not available for {job['company']}. Skipping.")
                    continue
                
                easy_apply_button.click()
                time.sleep(2)
                
                # --- The Easy Apply Flow ---
                # LinkedIn's Easy Apply modal is dynamic (multiple steps: contact info, resume upload, questions).
                # We will attempt to click "Next" until we hit the "Review" or "Submit application" button.
                
                max_steps = 10
                for step in range(max_steps):
                    # 1. Handle Resume Upload if present
                    upload_input = page.locator("input[type='file'][name='file']")
                    if upload_input.count() > 0 and os.path.exists(abs_pdf_path):
                        print(f"📄 Uploading tailored CV: {abs_pdf_path}")
                        upload_input.set_input_files(abs_pdf_path)
                        time.sleep(2)
                        
                    # 2. Look for Next/Review/Submit buttons
                    next_button = page.locator("button[aria-label='Continue to next step']")
                    review_button = page.locator("button[aria-label='Review your application']")
                    submit_button = page.locator("button[aria-label='Submit application']")
                    
                    if submit_button.is_visible():
                        print("✅ Reached Submit stage.")
                        # submit_button.click() # UNCOMMENT TO ACTUALLY SUBMIT
                        print("🛑 Dry Run: Stopping before actual submission. Click manually if desired.")
                        time.sleep(5)
                        break
                    elif review_button.is_visible():
                        review_button.click()
                        time.sleep(2)
                    elif next_button.is_visible():
                        next_button.click()
                        time.sleep(2)
                    else:
                        print("⚠️ Cannot proceed further automatically. Form might require manual input (e.g., radio buttons).")
                        time.sleep(10) # Give user time to manually intervene
                        break

                # Close modal if we didn't submit
                close_btn = page.locator("button[aria-label='Dismiss']")
                if close_btn.is_visible():
                    close_btn.click()
                    page.locator("button[data-control-name='discard_application_confirm_btn']").click(timeout=3000)

            except Exception as e:
                print(f"❌ Error applying to {job['company']}: {e}")

        browser.close()

if __name__ == "__main__":
    apply_to_jobs()
