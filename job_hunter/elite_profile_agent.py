import os
import json
import requests
from dotenv import load_dotenv

load_dotenv()

LITELLM_URL = os.getenv("LITELLM_URL", "http://100.111.193.54:4000/v1/chat/completions")
MODEL = "adraca-prime"

def generate_elite_profile(base_cv_text, platform="Toptal"):
    print(f"🎨 Crafting Elite Profile for {platform}...")
    
    prompt = f"""
    You are an expert talent agent for the top 3% of software engineers.
    I am applying for {platform}. This platform is extremely selective.
    
    Here is my base CV/Profile:
    {base_cv_text}
    
    Please provide:
    1. A 'Top 3%' Bio (max 500 characters) that emphasizes leadership, PhD research, and multimillion-dollar business impact.
    2. A technical 'Elevator Pitch' for a Senior AI/Cloud Architect role.
    3. 5 specific 'Success Stories' (one-sentence each) quantified with dollar amounts or percentages.
    
    Output format:
    ---BIO---
    [Bio]
    ---PITCH---
    [Pitch]
    ---SUCCESS STORIES---
    - [Story 1]
    ...
    """
    
    payload = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.8
    }
    
    try:
        response = requests.post(LITELLM_URL, json=payload, timeout=30)
        return response.json()['choices'][0]['message']['content'].strip()
    except Exception as e:
        print(f"❌ Error generating elite profile: {e}")
        return None

if __name__ == "__main__":
    with open("data/base_cv.md", "r") as f:
        cv = f.read()
    
    toptal_profile = generate_elite_profile(cv, "Toptal")
    print(toptal_profile)
    
    with open("data/elite_profiles.md", "w") as f:
        f.write(f"# Elite Network Profiles\n\n## Toptal\n{toptal_profile}")
