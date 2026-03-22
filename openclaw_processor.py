#!/usr/bin/env python3
import sys
import json
import requests
from datetime import datetime

# Configuration - Using verified Oracle LiteLLM Gateway model
LITELLM_URL = "http://100.114.174.49:4000/v1/chat/completions"
API_KEY = "sk-sovereign-gateway-2026"
OBSIDIAN_PATH = "/home/abhishek/ObsidianVault/03_Active_Projects/OpenClaw/Experimentations.md"

def analyze_message(content):
    """Uses LLM to categorize and structure the WhatsApp message with deep analysis."""
    current_date = datetime.now().strftime('%Y-%m-%d')
    
    prompt = f"""
    Analyze the following WhatsApp content (link/idea) for an innovation experimentation to-do list.
    Today's date is {current_date}.
    
    TASK:
    1. Identify the core intent (Tech Trick, Innovation Idea, Research Lead, or General Experiment).
    2. Extract URLs.
    3. Provide a DETAILED summary of what this is about and WHY it might be useful for experimentation.
    4. Format the output as a Markdown task item (- [ ]).
    
    CONTENT: {content}
    
    OUTPUT FORMAT (Markdown Task):
    - [ ] **Short Title**: Detailed Summary. [Link](URL)
    """
    
    payload = {
        "model": "research-pro",
        "messages": [{"role": "user", "content": prompt}]
    }
    headers = {
        "Authorization": f"Bearer {API_KEY}",
        "Content-Type": "application/json"
    }
    
    try:
        response = requests.post(LITELLM_URL, json=payload, headers=headers, timeout=20)
        result = response.json()
        return result['choices'][0]['message']['content'].strip()
    except Exception as e:
        return f"- [ ] **Manual Entry**: {content} (Error in LLM processing)"

def append_to_obsidian(markdown_task):
    """Appends the task to the Active Experimentation Queue section."""
    try:
        with open(OBSIDIAN_PATH, "r") as f:
            lines = f.readlines()
        
        new_lines = []
        found_queue = False
        appended = False
        
        for line in lines:
            new_lines.append(line)
            if "## 📋 Active Experimentation Queue" in line:
                found_queue = True
            
            # Append right after the header line if we just found it
            if found_queue and not appended:
                new_lines.append(markdown_task + "\n")
                appended = True
        
        with open(OBSIDIAN_PATH, "w") as f:
            f.writelines(new_lines)
        return True
    except Exception as e:
        print(f"Error: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit(1)
    
    raw_content = sys.argv[1]
    task_item = analyze_message(raw_content)
    append_to_obsidian(task_item)
