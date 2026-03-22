import os
import subprocess

SOURCE_CV = "/home/abhishek/Desktop/Abhishek Professional CV May 2026.pdf"
DEST_MD = "data/base_cv.md"

def update_cv():
    if not os.path.exists(SOURCE_CV):
        print(f"❌ Source CV not found at {SOURCE_CV}")
        return
        
    print(f"🔄 Extracting text from {SOURCE_CV}...")
    try:
        subprocess.run(["pdftotext", SOURCE_CV, "data/temp_cv.txt"], check=True)
        with open("data/temp_cv.txt", "r") as f:
            text = f.read()
            
        # Add website info to the top of the base CV for better context
        header = "# Abhishek Khaparde\n\nWebsite: https://abhishekkhaparde.com\nLinkedIn: https://www.linkedin.com/in/abhishek-khaparde/\n\n"
        
        with open(DEST_MD, "w") as f:
            f.write(header + text)
            
        os.remove("data/temp_cv.txt")
        print(f"✅ Successfully updated {DEST_MD} with latest CV and website links.")
    except Exception as e:
        print(f"❌ Failed to update CV: {e}")

if __name__ == "__main__":
    update_cv()
