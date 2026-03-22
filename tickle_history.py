import time
import sys
from neonize.client import NewClient
from neonize.events import HistorySyncEv, ConnectedEv
import logging

client = NewClient("openclaw")

@client.event(ConnectedEv)
def on_connected(client: NewClient, event: ConnectedEv):
    print("✅ Connected. Waiting for history events...")
    sys.stdout.flush()

@client.event(HistorySyncEv)
def on_history(client: NewClient, event: HistorySyncEv):
    print(f"📦 RECEIVED HISTORY SYNC! Type: {event.Data.syncType}")
    print(f"Conversations: {len(event.Data.conversations)}")
    sys.stdout.flush()
    # Log details to a file for later processing
    with open("/opt/openclaw/history_dump.txt", "a") as f:
        f.write(f"Sync Type: {event.Data.syncType}\n")
        for conv in event.Data.conversations:
            f.write(f"Chat: {conv.id}\n")
            for msg in conv.messages:
                try:
                    f.write(f" - {msg.message.message.conversation}\n")
                except:
                    pass

if __name__ == "__main__":
    print("🚀 Starting history listener for 60 seconds...")
    sys.stdout.flush()
    # We use a thread to stop it after 60s
    import threading
    t = threading.Thread(target=client.connect)
    t.daemon = True
    t.start()
    
    time.sleep(60)
    print("Terminating listener.")
