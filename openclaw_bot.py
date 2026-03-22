import requests
import sys
import os
import time
from neonize.client import NewClient
from neonize.events import MessageEv, ConnectedEv, HistorySyncEv
import logging

# Configuration
SKULLSAINT_API = "http://100.111.193.54:9876/process"

client = NewClient("openclaw")

@client.event(ConnectedEv)
def on_connected(client: NewClient, event: ConnectedEv):
    print("\n✅ OpenClaw is LIVE and monitoring.")
    sys.stdout.flush()

@client.event(HistorySyncEv)
def on_history_sync(client: NewClient, event: HistorySyncEv):
    print(f"📦 DEBUG: HistorySync received! Count: {len(event.Data.conversations)}")
    sys.stdout.flush()
    
    for conv in event.Data.conversations:
        for msg in conv.messages:
            try:
                # Log everything for discovery
                text = msg.message.message.conversation or msg.message.message.extendedTextMessage.text
                if text:
                    print(f"DEBUG: Found in history: {text[:30]}...")
                    sys.stdout.flush()
                    if "http" in text or "www." in text:
                        requests.post(SKULLSAINT_API, json={"message": text}, timeout=30)
            except:
                continue

@client.event(MessageEv)
def on_message(client: NewClient, event: MessageEv):
    # Log sender for debugging
    try:
        print(f"DEBUG: Real-time msg from {event.Info.Sender}. IsFromMe: {event.Info.MessageSource.IsFromMe}")
        sys.stdout.flush()
    except:
        pass

    try:
        if not event.Info.MessageSource.IsFromMe:
            return
    except:
        return
    
    msg = event.Message
    text = msg.conversation or (msg.extendedTextMessage and msg.extendedTextMessage.text)
    if not text:
        text = (msg.imageMessage and msg.imageMessage.caption) or (msg.videoMessage and msg.videoMessage.caption)
        
    if text:
        preview = (text[:50] + '...') if len(text) > 50 else text
        print(f"📥 Captured Signal: {preview}")
        sys.stdout.flush()
        
        try:
            resp = requests.post(SKULLSAINT_API, json={"message": text}, timeout=30)
            print(f"🚀 Pushed to Obsidian. Status: {resp.status_code}")
            sys.stdout.flush()
        except Exception as e:
            print(f"⚠️ Error: {e}")
            sys.stdout.flush()

if __name__ == "__main__":
    client.connect()
