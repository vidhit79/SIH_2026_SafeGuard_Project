import speech_recognition as sr
import time

print("=" * 55)
print("       SAFEGUARD AI - MICROPHONE TEST")
print("=" * 55)

recognizer = sr.Recognizer()

with sr.Microphone() as source:

    print()
    print("Calibrating microphone...")
    recognizer.adjust_for_ambient_noise(source, duration=2)

    print("Microphone: READY")
    print()
    print("Say:")
    print("    YES, I AM OKAY")
    print()
    print("You have 5 seconds...")
    print()

    try:

        audio = recognizer.listen(
            source,
            timeout=5,
            phrase_time_limit=5
        )

        print("Audio captured.")
        print("Converting speech to text...")

        text = recognizer.recognize_google(
            audio
        )

        print()
        print("YOU SAID:")
        print(text)
        print()

    except sr.WaitTimeoutError:

        print()
        print("NO SPEECH DETECTED.")

    except sr.UnknownValueError:

        print()
        print("Speech was detected, but it could not be understood.")

    except sr.RequestError as error:

        print()
        print("Speech recognition service error:")
        print(error)

print()
print("Microphone test completed.")