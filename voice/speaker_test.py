import pyttsx3
import time


def speak(message):

    print()
    print("SPEAKING:")
    print(message)

    # Create a fresh TTS engine every time
    engine = pyttsx3.init()

    engine.setProperty("rate", 145)
    engine.setProperty("volume", 1.0)

    engine.say(message)
    engine.runAndWait()

    # Properly stop this engine
    engine.stop()

    time.sleep(1)


print("=" * 60)
print("       SAFEGUARD SPEAKER TEST")
print("=" * 60)

speak("Question one. Are you okay?")

speak("Question two. Can you hear me?")

speak("Question three. Do you need emergency assistance?")

speak("Emergency verification completed.")

print()
print("Speaker test completed.")