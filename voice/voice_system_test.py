import pyttsx3
import speech_recognition as sr
import time


# ============================================================
# SAFEGUARD AI - COMBINED SPEAKER + MICROPHONE TEST
# ============================================================

print("=" * 65)
print("        SAFEGUARD AI - VOICE SYSTEM TEST")
print("=" * 65)


# ============================================================
# SPEAKER
# ============================================================

def speak(message):

    print()
    print("🔊 SAFEGUARD:")
    print(message)

    try:

        # Create a NEW engine every time
        engine = pyttsx3.init()

        engine.setProperty("rate", 145)
        engine.setProperty("volume", 1.0)

        engine.say(message)
        engine.runAndWait()
        engine.stop()

        time.sleep(1)

    except Exception as error:

        print("Speaker error:")
        print(error)


# ============================================================
# MICROPHONE
# ============================================================

recognizer = sr.Recognizer()

recognizer.energy_threshold = 300
recognizer.dynamic_energy_threshold = True

try:

    microphone = sr.Microphone()

except Exception as error:

    print()
    print("❌ Microphone initialization failed.")
    print(error)
    exit()


# ============================================================
# MICROPHONE CALIBRATION
# ============================================================

print()
print("🎤 Calibrating microphone...")
print("Please remain silent for 2 seconds.")

with microphone as source:

    recognizer.adjust_for_ambient_noise(
        source,
        duration=2
    )

print("✓ Microphone ready.")


# ============================================================
# LISTEN
# ============================================================

def listen():

    print()
    print("🎤 LISTENING...")
    print("Speak now.")

    try:

        with microphone as source:

            audio = recognizer.listen(
                source,
                timeout=7,
                phrase_time_limit=6
            )

        print("✓ Audio captured.")
        print("🧠 Converting speech to text...")

        text = recognizer.recognize_google(
            audio
        )

        text = text.lower().strip()

        print()
        print("👤 YOU SAID:")
        print(text)

        return text


    except sr.WaitTimeoutError:

        print()
        print("⏱ No speech detected.")

        return ""


    except sr.UnknownValueError:

        print()
        print("⚠ Speech was detected but could not be understood.")

        return ""


    except sr.RequestError as error:

        print()
        print("❌ Speech recognition service error:")
        print(error)

        return ""


# ============================================================
# START
# ============================================================

speak(
    "SafeGuard voice system is ready."
)

time.sleep(1)


# ============================================================
# QUESTION 1
# ============================================================

speak(
    "Are you okay? Can you hear me?"
)

response1 = listen()


if response1:

    speak(
        "I heard you say " + response1
    )

else:

    speak(
        "I did not receive a response."
    )


# ============================================================
# QUESTION 2
# ============================================================

time.sleep(1)

speak(
    "Question two. Are you able to respond?"
)

response2 = listen()


if response2:

    speak(
        "I heard you say " + response2
    )

else:

    speak(
        "I did not receive a response."
    )


# ============================================================
# QUESTION 3
# ============================================================

time.sleep(1)

speak(
    "Question three. Do you need emergency assistance?"
)

response3 = listen()


if response3:

    speak(
        "I heard your response."
    )

else:

    speak(
        "No response received."
    )


# ============================================================
# FINISHED
# ============================================================

print()
print("=" * 65)
print("        VOICE SYSTEM TEST COMPLETED")
print("=" * 65)