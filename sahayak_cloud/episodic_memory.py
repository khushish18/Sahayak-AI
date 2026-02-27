from datetime import datetime
import json
import os
import requests

# ---------------------------------
# Configuration
# ---------------------------------
BASE_DIR = os.path.dirname(__file__)
MEMORY_FILE = os.path.join(BASE_DIR, "memory_db.json")
MAX_MEMORY_ENTRIES = 500

# 🔴 Add your Telegram details here
TELEGRAM_TOKEN = "8548152777:AAElCNSLCBkzhKdoJEtvOAEQzG-rzmrr0oc"
CHAT_ID = "2091225757"


# ---------------------------------
# Load Memory Safely
# ---------------------------------
def load_memory():
    if not os.path.exists(MEMORY_FILE):
        return []

    try:
        with open(MEMORY_FILE, "r") as f:
            return json.load(f)
    except Exception:
        print("⚠ Memory file corrupted. Resetting...")
        return []


# ---------------------------------
# Save Memory
# ---------------------------------
def save_memory(memory):
    with open(MEMORY_FILE, "w") as f:
        json.dump(memory, f, indent=4)


# ---------------------------------
# Create Episode
# ---------------------------------
def create_episode(patient_id, event_type, objects, image_path, person_name="Unknown"):

    memory = load_memory()

    objects = list(set(objects))

    if person_name != "Unknown" and "person" in objects:
        objects.remove("person")

    # Skip useless memory (face only)
    if not objects and person_name != "Unknown":
        print("⚠ Skipping empty object memory")
        return None

    episode = {
        "Who": person_name,
        "What": objects,
        "When": datetime.now().isoformat(),
        "Where": "Room_1",
        "EventType": event_type,
        "Evidence": image_path
    }

    memory.append(episode)

    if len(memory) > MAX_MEMORY_ENTRIES:
        memory = memory[-MAX_MEMORY_ENTRIES:]

    save_memory(memory)

    print("🧠 Episode Stored:", episode)

    return episode


# ---------------------------------
# Smart Query Engine
# ---------------------------------
def query_memory(object_name=None, person_name=None):

    memory = load_memory()

    if not memory:
        return None

    # Normalize input
    object_name = object_name.lower() if object_name else None
    person_name = person_name.lower() if person_name else None

    # Synonyms
    synonyms = {
        "phone": "cell phone",
        "mobile": "cell phone",
        "cellphone": "cell phone",
        "glasses": "glasses",
        "spectacles": "glasses"
    }

    if object_name in synonyms:
        object_name = synonyms[object_name]

    # Search latest first
    for episode in reversed(memory):

        who = episode.get("Who", "").lower()
        objects = [obj.lower() for obj in episode.get("What", [])]

        # Object only query
        if object_name and object_name in objects:
            return episode

        # Person only query
        if person_name and person_name == who:
            return episode

    return None


# ---------------------------------
# Telegram Photo Sender
# ---------------------------------
def send_telegram_photo(image_path, caption):

    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendPhoto"

        with open(image_path, "rb") as photo:

            files = {"photo": photo}
            data = {
                "chat_id": CHAT_ID,
                "caption": caption
            }

            requests.post(url, files=files, data=data)

    except Exception as e:
        print("⚠ Telegram send failed:", e)


# ---------------------------------
# Generate Natural Language Response
# ---------------------------------
def generate_response(episode):

    if not episode:
        return "I could not find that in memory."

    who = episode["Who"]
    objects = episode["What"]
    when = episode["When"]
    where = episode["Where"]

    if objects:
        obj_text = ", ".join(objects)
        caption = f"I last saw your {obj_text} in {where} at {when}"
    else:
        caption = f"{who} was last seen in {where} at {when}"

    # 🔥 Send image to Telegram automatically
    send_telegram_photo(episode["Evidence"], caption)

    return caption