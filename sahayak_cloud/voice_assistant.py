import speech_recognition as sr
import pyttsx3
import requests

# ---------------------------------
# CONFIG
# ---------------------------------
SERVER_URL = "http://127.0.0.1:5000/query"   # your Flask IP
MIC_INDEX = 2  # <-- your working mic index

# ---------------------------------
# INIT SPEECH ENGINE
# ---------------------------------
engine = pyttsx3.init()
engine.setProperty("rate", 165)


def speak(text):
    print("🗣 Assistant:", text)
    engine.say(text)
    engine.runAndWait()


# ---------------------------------
# LISTEN FUNCTION
# ---------------------------------
def listen():
    recognizer = sr.Recognizer()

    with sr.Microphone(device_index=MIC_INDEX) as source:
        print("🎤 Listening...")
        recognizer.adjust_for_ambient_noise(source, duration=1)
        audio = recognizer.listen(source, timeout=5, phrase_time_limit=6)

    try:
        text = recognizer.recognize_google(audio)
        print("🧑 You said:", text)
        return text.lower()
    except:
        return None


# ---------------------------------
# SIMPLE QUERY PARSER
# ---------------------------------
def extract_object(text):

    keywords = [
        "phone",
        "cell phone",
        "laptop",
        "bottle",
        "remote",
        "book",
        "glasses"
    ]

    for word in keywords:
        if word in text:
            return word

    return None


# ---------------------------------
# CLOUD QUERY
# ---------------------------------
def query_cloud(object_name):

    try:
        response = requests.post(
            SERVER_URL,
            json={"object": object_name}
        )

        if response.status_code == 200:
            data = response.json()

            if data["status"] == "found":
                return data["response"]

            return "I could not find that in memory."

        return "Server error."

    except:
        return "Unable to connect to cloud."


# ---------------------------------
# MAIN LOOP
# ---------------------------------
def run_assistant():

    speak("Sahayak assistant ready.")

    while True:

        text = listen()

        if not text:
            speak("Sorry, I did not understand.")
            continue

        if "exit" in text or "stop" in text:
            speak("Goodbye.")
            break

        obj = extract_object(text)

        if obj:
            answer = query_cloud(obj)
            speak(answer)
        else:
            speak("Please ask about an object.")


if __name__ == "__main__":
    run_assistant()