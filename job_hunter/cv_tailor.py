import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

LITELLM_URL = os.getenv("LITELLM_URL", "http://100.111.193.54:4000/v1/chat/completions")
MODEL = "adraca-prime"
DATA_DIR = "data"
OUTBOX_DIR = "Outbox"

def tailor_application(job_data, base_cv_text):
    print(f"🤖 Tailoring application for: {job_data['title']} at {job_data['company']}...")
    
    prompt = f"""
    You are an expert executive talent agent for elite B2B contractors.
    I am applying for the following ELITE CONTRACTOR role:
    
    JOB TITLE: {job_data['title']}
    COMPANY: {job_data['company']}
    DESCRIPTION:
    {job_data['description']}
    
    Here is my base profile (PhD IIT Kanpur, 15+ years Accenture Leadership, Founder of Adraca):
    {base_cv_text}
    
    STRATEGY (B2B RATE PROTECTION):
    - Position the application as a B2B engagement via 'Adraca (Europe)'.
    - DO NOT emphasize local geographic markers that trigger offshore rate-cutting.
    - Focus on 'Global/Remote' availability and 'European B2B' compliance.
    - Pitch as a 'Strategic Lead Architect' who provides PhD-level oversight and a high-velocity team.
    - Emphasize multimillion-dollar ROI ($52M impact) to justify premium executive rates.
    
    Please provide:
    1. A 'B2B Executive' Cover Letter (under 250 words) focused on a partnership via Adraca.
    2. A tailored CV in Markdown. Header MUST lead with 'Adraca (Europe) | PhD IIT Kanpur | Strategic AI Architect'.
    
    Output format MUST be:
    ---COVER LETTER---
    [Content]
    ---TAILORED CV---
    [Markdown Content]
    """
    
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.7
    }
    
    try:
        response = requests.post(LITELLM_URL, json=payload, timeout=60)
        response.raise_for_status()
        result_text = response.json()['choices'][0]['message']['content'].strip()
        
        # Parse output
        parts = result_text.split("---TAILORED CV---")
        if len(parts) == 2:
            cover_letter = parts[0].replace("---COVER LETTER---", "").strip()
            tailored_cv = parts[1].strip()
            return cover_letter, tailored_cv
        else:
            print("⚠️ Unexpected response format from LLM.")
            return None, None
            
    except Exception as e:
        print(f"❌ Error during LLM processing: {e}")
        return None, None

def process_jobs():
    if not os.path.exists(OUTBOX_DIR):
        os.makedirs(OUTBOX_DIR)
        
    jobs_file = os.path.join(DATA_DIR, "scraped_jobs.json")
    base_cv_file = os.path.join(DATA_DIR, "base_cv.md")
    
    if not os.path.exists(jobs_file):
        print("❌ No scraped jobs found. Run linkedin_scraper.py first.")
        return
        
    if not os.path.exists(base_cv_file):
        print("❌ Base CV not found. Please create data/base_cv.md with your master resume.")
        # Create a dummy one for now
        with open(base_cv_file, "w") as f:
            f.write("# Abhishek Khaparde\n## Senior Software Engineer & Contractor\n\nExperience:\n- 10+ years building scalable backend systems.\n- Python, Go, Cloud Infrastructure.")
        print("Created placeholder data/base_cv.md. Please update it with your actual details.")
        
    with open(jobs_file, "r") as f:
        jobs = json.load(f)
        
    with open(base_cv_file, "r") as f:
        base_cv = f.read()
        
    for i, job in enumerate(jobs):
        safe_company = "".join([c if c.isalnum() else "_" for c in job['company']])
        cv_out_path = os.path.join(OUTBOX_DIR, f"CV_Abhishek_{safe_company}.md")
        cl_out_path = os.path.join(OUTBOX_DIR, f"CoverLetter_{safe_company}.txt")
        
        # Skip if already processed
        if os.path.exists(cv_out_path):
            print(f"⏩ Already processed {job['company']}, skipping...")
            continue
            
        cover_letter, tailored_cv = tailor_application(job, base_cv)
        
        if cover_letter and tailored_cv:
            with open(cl_out_path, "w") as f:
                f.write(cover_letter)
            with open(cv_out_path, "w") as f:
                f.write(tailored_cv)
                
            print(f"✅ Generated tailored assets for {job['company']}")
            
            # Optional: Convert Markdown to PDF
            try:
                import markdown
                import pdfkit
                html = markdown.markdown(tailored_cv)
                pdf_path = cv_out_path.replace(".md", ".pdf")
                pdfkit.from_string(html, pdf_path)
                print(f"📄 Created PDF: {pdf_path}")
            except Exception as e:
                print(f"⚠️ Could not generate PDF (ensure wkhtmltopdf is installed system-wide): {e}")
                
if __name__ == "__main__":
    process_jobs()
