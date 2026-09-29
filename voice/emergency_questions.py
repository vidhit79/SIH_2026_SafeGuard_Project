import pyttsx3
import speech_recognition as sr
import time


# ============================================================
# SAFEGUARD AI - VOICE EMERGENCY VERIFICATION
# ============================================================

print("=" * 60)
print("       SAFEGUARD AI - VOICE VERIFICATION")
print("=" * 60)


# ------------------------------------------------------------
# TEXT TO SPEECH
# ------------------------------------------------------------

engine = pyttsx3.init()

engine.setProperty("rate", 145)
engine.setProperty("volume", 1.0)


# ------------------------------------------------------------
# SPEECH RECOGNITION
# ------------------------------------------------------------

recognizer = sr.Recognizer()


# ------------------------------------------------------------
# MICROPHONE SETUP
# ------------------------------------------------------------

print()
print("Initializing microphone...")

try:

    microphone = sr.Microphone()

except Exception as e:

    print("ERROR: Microphone could not be initialized.")
    print(e)
    exit()


# ------------------------------------------------------------
# CALIBRATE ONCE
# ------------------------------------------------------------

with microphone as source:

    print("Calibrating microphone for background noise...")

    recognizer.adjust_for_ambient_noise(
        source,
        duration=2
    )

print("Microphone: READY")


# ------------------------------------------------------------
# SPEAK
# ------------------------------------------------------------

def speak(message):

    print()
    print("🔊 SAFEGUARD:")
    print(message)

    engine.say(message)
    engine.runAndWait()

    # Small pause so the microphone doesn't immediately
    # capture the speaker's audio.
    time.sleep(0.5)


# ------------------------------------------------------------
# LISTEN
# ------------------------------------------------------------

def listen():

    print()
    print("🎤 LISTENING...")
    print("Please answer now.")

    try:

        with microphone as source:

            audio = recognizer.listen(
                source,
                timeout=6,
                phrase_time_limit=5
            )


        print("✓ Audio captured.")
        print("Processing...")

        text = recognizer.recognize_google(
            audio
        )

        text = text.lower().strip()

        print("👤 RIDER:")
        print(text)

        return text


    except sr.WaitTimeoutError:

        print("⏱ NO RESPONSE.")

        return ""


    except sr.UnknownValueError:

        print("⚠ Speech could not be understood.")

        return ""


    except sr.RequestError as e:

        print("⚠ Speech recognition service error.")
        print(e)

        return ""


# ------------------------------------------------------------
# CHECK POSITIVE RESPONSE
# ------------------------------------------------------------

def rider_is_ok(text):

    positive_words = [

        "yes",
        "yeah",
        "yep",
        "okay",
        "ok",
        "i'm okay",
        "i am okay",
        "i am fine",
        "i'm fine",
        "fine",
        "good",
        "no problem"

    ]

    for word in positive_words:

        if word in text:

            return True

    return False


# ------------------------------------------------------------
# EMERGENCY VERIFICATION
# ------------------------------------------------------------

def emergency_verification():

    questions = [

        "Are you okay? Can you hear me?",

        "Can you respond to me? Please say yes if you are okay.",

        "Do you need emergency assistance? Please answer yes or no."

    ]


    for i, question in enumerate(
        questions,
        start=1
    ):

        print()
        print("=" * 60)
        print(f"QUESTION {i} OF 3")
        print("=" * 60)


        # Speak question
        speak(question)


        # Listen
        response = listen()


        # ----------------------------------------------------
        # Rider is okay
        # ----------------------------------------------------

        if response:

            if rider_is_ok(response):

                print()
                print("=" * 60)
                print("🟢 RIDER RESPONSE: OK")
                print("🟢 EMERGENCY CANCELLED")
                print("=" * 60)

                speak(
                    "Thank you. Emergency assistance has been cancelled."
                )

                return "SAFE"


            else:

                print()
                print("⚠ Response received but not recognized as safe.")


        # ----------------------------------------------------
        # No response
        # ----------------------------------------------------

        else:

            print()
            print("⚠ No clear response.")


        # ----------------------------------------------------
        # Move to next question
        # ----------------------------------------------------

        if i < 3:

            print()
            print("Moving to next question...")
            time.sleep(1)


    # --------------------------------------------------------
    # Emergency
    # --------------------------------------------------------

    print()
    print("=" * 60)
    print("🚨 NO SATISFACTORY RESPONSE")
    print("🚨 EMERGENCY CONFIRMED")
    print("=" * 60)


    speak(
        "No response received. Emergency assistance will be requested."
    )


    return "EMERGENCY"


# ============================================================
# START
# ============================================================

result = emergency_verification()


print()
print("=" * 60)
print("FINAL RESULT:", result)
print("=" * 60)