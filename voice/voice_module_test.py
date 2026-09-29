from voice_module import SafeGuardVoice

print("=" * 60)
print("SAFEGUARD VOICE MODULE TEST")
print("=" * 60)

voice = SafeGuardVoice()

result = voice.verify_rider()

print()
print("=" * 60)
print("FINAL RESULT:", result)
print("=" * 60)