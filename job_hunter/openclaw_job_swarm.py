import os
import sys
import time

def print_header(title):
    print("\n" + "="*50)
    print(f"🚀 {title}")
    print("="*50)

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    os.chdir(base_dir)

    # 1. Check Authentication
    if not os.path.exists(".auth/linkedin.json"):
        print_header("INITIAL SETUP REQUIRED")
        print("You must authenticate with LinkedIn first.")
        os.system("python linkedin_auth_saver.py")
        if not os.path.exists(".auth/linkedin.json"):
            print("❌ Authentication failed. Exiting.")
            sys.exit(1)

    # 2. Scrape Jobs
    print_header("PHASE 1: HUNTING JOBS")
    print("Executing linkedin_scraper.py...")
    os.system("python linkedin_scraper.py")

    # 3. Tailor CVs
    print_header("PHASE 2: TAILORING CVs & COVER LETTERS")
    print("Executing cv_tailor.py via LiteLLM...")
    if not os.path.exists("data/base_cv.md"):
        print("⚠️ Warning: Creating placeholder base_cv.md. Please fill this in later.")
    os.system("python cv_tailor.py")

    # 4. Apply to Jobs
    print_header("PHASE 3: AUTOMATED APPLICATION")
    print("Executing linkedin_applier.py...")
    print("⚠️ Note: The applier is set to DRY RUN mode by default (stops before clicking Submit).")
    print("Edit linkedin_applier.py and uncomment 'submit_button.click()' to enable actual submission.")
    time.sleep(2)
    os.system("python linkedin_applier.py")

    print_header("SWARM EXECUTION COMPLETE")

if __name__ == "__main__":
    main()
