import pyttsx3

print("Starting SafeGuard voice system...")

engine = pyttsx3.init()

engine.setProperty("rate", 150)
engine.setProperty("volume", 1.0)

message = "Are you okay? Can you hear me?"

print("SafeGuard says:")
print(message)

engine.say(message)
engine.runAndWait()

print("Voice test completed.")