import os
import time
import json
import urllib.parse
from playwright.sync_api import sync_playwright

AUTH_FILE = ".auth/linkedin.json"
DATA_DIR = "data"

def search_jobs(keyword="Contractor", location="Europe", limit=10):
    if not os.path.exists(AUTH_FILE):
        print(f"❌ Authentication file {AUTH_FILE} not found. Run linkedin_auth_saver.py first.")
        return []

    print(f"🔍 Searching LinkedIn for '{keyword}' in '{location}'...")
    
    encoded_keyword = urllib.parse.quote(keyword)
    encoded_location = urllib.parse.quote(location)
    # f_WT=3 (Contract), f_AL=true (Easy Apply)
    search_url = f"https://www.linkedin.com/jobs/search/?keywords={encoded_keyword}&location={encoded_location}&f_WT=3&f_AL=true&sortBy=DD"

    jobs = []
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(storage_state=AUTH_FILE)
        page = context.new_page()
        
        page.goto(search_url)
        time.sleep(5) # Let the page load
        
        try:
            # Scroll to load job list
            for _ in range(3):
                page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
                time.sleep(2)
                
            job_cards = page.locator(".job-card-container").all()
            
            for i, card in enumerate(job_cards):
                if i >= limit:
                    break
                    
                try:
                    title_elem = card.locator(".job-card-list__title")
                    title = title_elem.inner_text().strip()
                    
                    company_elem = card.locator(".job-card-container__primary-description")
                    company = company_elem.inner_text().strip()
                    
                    link = title_elem.get_attribute("href")
                    if link and link.startswith("/"):
                        link = f"https://www.linkedin.com{link.split('?')[0]}"
                    
                    print(f"[{i+1}/{limit}] Found: {title} at {company}")
                    
                    # Click to load details
                    card.click()
                    time.sleep(3) # Wait for details pane
                    
                    description = page.locator("#job-details").inner_text().strip()
                    
                    jobs.append({
                        "title": title,
                        "company": company,
                        "url": link,
                        "description": description
                    })
                    
                except Exception as e:
                    print(f"⚠️ Error parsing job card: {e}")
                    
        except Exception as e:
            print(f"❌ Error during job search: {e}")
            
        browser.close()
        
    print(f"✅ Successfully scraped {len(jobs)} jobs.")
    
    # Save raw data
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
    
    output_file = os.path.join(DATA_DIR, "scraped_jobs.json")
    with open(output_file, "w") as f:
        json.dump(jobs, f, indent=4)
        
    return jobs

if __name__ == "__main__":
    search_jobs(keyword="Contractor Software Engineer", location="Europe", limit=5)
