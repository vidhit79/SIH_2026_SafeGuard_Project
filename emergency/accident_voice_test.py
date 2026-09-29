import sys
import os
import time

# Add the SafeGuard project root to Python's search path
PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.insert(0, PROJECT_ROOT)

from voice.voice_module import SafeGuardVoice


print("=" * 65)
print("       SAFEGUARD AI - ACCIDENT VOICE TEST")
print("=" * 65)

print()
print("Simulating accident detection...")
time.sleep(2)

print()
print("🚨 POSSIBLE ACCIDENT DETECTED")
print()


# Start voice verification
voice = SafeGuardVoice()

result = voice.verify_rider()


print()
print("=" * 65)

if result == "SAFE":

    print("🟢 RIDER VERIFIED SAFE")
    print("🟢 EMERGENCY CANCELLED")

else:

    print("🚨 EMERGENCY CONFIRMED")
    print("🚨 MOVING TO EMERGENCY RESPONSE")

print("=" * 65)