
import subprocess


# ============================================================
# SAFEGUARD AI - ANDROID SMS TEST
# ============================================================

DESTINATION = "7757875121"

MESSAGE = (
    "SAFEGUARD AI EMERGENCY - "
    "Accident detected - "
    "Severity HIGH - "
    "GPS 17.685879,75.913932 - "
    "Hospital Sai Hospital - "
    "Evidence http://192.168.1.6:5000"
)


print("=" * 70)
print("       SAFEGUARD AI - ANDROID SMS TEST")
print("=" * 70)

print()
print("Destination:")
print(DESTINATION)

print()
print("Opening Android SMS composer...")


# ============================================================
# ADB COMMAND
# ============================================================

command = [
    "adb",
    "shell",
    "am",
    "start",
    "--user",
    "0",
    "-n",
    "com.android.mms/.ui.ComposeMessageRouterActivity",
    "-d",
    "smsto:" + DESTINATION,
    "--es",
    "sms_body",
    MESSAGE
]


try:

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace"
    )

except Exception as error:

    print()
    print("Python error:")
    print(error)

    raise SystemExit(1)


print()


# ============================================================
# RESULT
# ============================================================

if result.returncode == 0:

    print("✓ ADB command completed.")

else:

    print("⚠ ADB returned an error.")


if result.stdout:

    print()
    print("ADB output:")
    print(result.stdout)


if result.stderr:

    print()
    print("ADB warning/error:")
    print(result.stderr)


print()
print("=" * 70)
print("Check the Android phone.")
print("The SMS should contain the SafeGuard test message.")
print("Do NOT send it yet.")
print("=" * 70)
