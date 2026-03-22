import requests
import yaml
import os
import time
import subprocess

# --- CONFIGURATION ---
GRIST_URL = "http://100.111.193.54:8484"
GRIST_API_KEY = "01e16d96fa66537cad7fe70ae285bc632246e145"
DOC_ID = "igQ25PduqdmiuRNyehmbWk"
TABLE_ID = "TRK_03_Career_PersonalJobs"

HOMEPAGE_CONFIG = "/home/abhishek/homepage/config/services.yaml"
NOMAD_URL = "http://127.0.0.1:4646"

def get_grist_stats():
    """Fetches job application counts from Grist."""
    headers = {"Authorization": f"Bearer {GRIST_API_KEY}"}
    try:
        res = requests.get(f"{GRIST_URL}/api/docs/{DOC_ID}/tables/{TABLE_ID}/records", headers=headers, timeout=10)
        if res.status_code == 200:
            records = res.json().get('records', [])
            total = len(records)
            applied = len([r for r in records if r['fields'].get('Status') == 'Applied'])
            return f"Jobs: {applied}/{total}"
    except Exception as e:
        return "Jobs: Error"
    return "Jobs: 0/0"

def get_nomad_stats():
    """Fetches count of running jobs from Nomad."""
    try:
        res = requests.get(f"{NOMAD_URL}/v1/jobs", timeout=5)
        if res.status_code == 200:
            jobs = res.json()
            running = len([j for j in jobs if j.get('Status') == 'running'])
            return f"Nomad: {running} Tasks"
    except:
        return "Nomad: Offline"
    return "Nomad: 0 Tasks"

def get_tailscale_stats():
    """Checks active Oracle VNIC nodes."""
    try:
        output = subprocess.check_output("tailscale status | grep vnic | grep active | wc -l", shell=True).decode().strip()
        return f"Fleet: {output} Nodes"
    except:
        return "Fleet: ?"

def update_homepage():
    """Updates the homepage services.yaml with a dynamic Pulse section."""
    job_stat = get_grist_stats()
    nomad_stat = get_nomad_stats()
    fleet_stat = get_tailscale_stats()
    
    pulse_text = f"{job_stat} | {nomad_stat} | {fleet_stat}"
    print(f"📡 Generating Pulse: {pulse_text}")

    if not os.path.exists(HOMEPAGE_CONFIG):
        print(f"❌ Homepage config not found: {HOMEPAGE_CONFIG}")
        return

    with open(HOMEPAGE_CONFIG, 'r') as f:
        data = yaml.safe_load(f)

    # Check if 'Supernova Pulse' section already exists
    section_name = "Supernova Pulse"
    found = False
    for i, section in enumerate(data):
        if isinstance(section, dict) and section_name in section:
            # Update existing entry
            data[i][section_name]["Swarm Health"]["description"] = pulse_text
            found = True
            break
    
    if not found:
        # Create new section at the top
        new_section = {
            section_name: {
                "Swarm Health": {
                    "icon": "supernova",
                    "href": "http://100.111.193.54:4646",
                    "description": pulse_text
                }
            }
        }
        data.insert(0, new_section)

    with open(HOMEPAGE_CONFIG, 'w') as f:
        yaml.dump(data, f, sort_keys=False)
    
    print("✅ Homepage successfully pulsed.")

if __name__ == "__main__":
    update_homepage()
