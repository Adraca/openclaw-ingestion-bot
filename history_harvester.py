import time
import sys
import os
from neonize.client import NewClient
import logging

# Configuration
SKULLSAINT_API = "http://100.111.193.54:9876/process"

client = NewClient("openclaw")

def harvest():
    print("🚀 Connecting to harvester...")
    import threading
    threading.Thread(target=client.connect, daemon=True).start()
    
    # Wait for connection
    for _ in range(10):
        if client.is_connected:
            break
        time.sleep(1)
    
    if not client.is_connected:
        print("❌ Failed to connect.")
        return

    me = client.get_me()
    if not me or not me.JID:
        print("❌ Could not determine own JID.")
        return
    
    print(f"✅ Logged in as: {me.PushName} ({me.JID})")
    
    # Try different methods to get history
    methods_to_try = ["get_messages", "get_chat_history", "fetch_messages"]
    
    messages = []
    found_method = None
    
    for method_name in methods_to_try:
        if hasattr(client, method_name):
            print(f"🔍 Trying method: {method_name}")
            try:
                # Most implementation use (jid, count)
                method = getattr(client, method_name)
                res = method(me.JID, count=100)
                if res:
                    messages = res
                    found_method = method_name
                    break
            except Exception as e:
                print(f"⚠️ Method {method_name} failed: {e}")
    
    if not found_method:
        print("❌ No direct history retrieval method found in this version of neonize.")
        print("💡 TIP: Try scrolling up in your self-chat on your phone to trigger a sync.")
        return

    print(f"📊 Found {len(messages)} historical messages via {found_method}.")
    
    count = 0
    for msg in messages:
        try:
            text = ""
            m = msg.Message
            if m.conversation:
                text = m.conversation
            elif m.extendedTextMessage and m.extendedTextMessage.text:
                text = m.extendedTextMessage.text
            
            if text and ("http" in text or "www." in text):
                print(f"🔗 Processing: {text[:50]}...")
                import requests
                requests.post(SKULLSAINT_API, json={"message": text}, timeout=10)
                count += 1
        except:
            continue
            
    print(f"🏁 Finished harvesting {count} links.")

if __name__ == "__main__":
    harvest()
