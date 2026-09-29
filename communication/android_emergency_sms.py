
import os
import json
import glob
import subprocess


# ============================================================
# SAFEGUARD AI - ANDROID EMERGENCY SMS
# ============================================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

OUTBOX_DIR = os.path.join(
    PROJECT_ROOT,
    "communication",
    "outbox"
)


# ============================================================
# FIND LATEST EMERGENCY PACKAGE
# ============================================================

packages = glob.glob(
    os.path.join(
        OUTBOX_DIR,
        "emergency_package_*.json"
    )
)


if not packages:

    print("ERROR: No emergency package found.")

    raise SystemExit(1)


latest_package = max(
    packages,
    key=os.path.getmtime
)


print("=" * 70)
print("       SAFEGUARD AI - ANDROID EMERGENCY SMS")
print("=" * 70)

print()
print("Latest emergency package:")
print(latest_package)


# ============================================================
# LOAD PACKAGE
# ============================================================

try:

    with open(
        latest_package,
        "r",
        encoding="utf-8"
    ) as file:

        package = json.load(file)

except Exception as error:

    print()
    print("ERROR: Could not read emergency package.")
    print(error)

    raise SystemExit(1)


# ============================================================
# EXTRACT DATA
# ============================================================

rider = package.get(
    "rider",
    {}
)

incident = package.get(
    "incident",
    {}
)

location = package.get(
    "location",
    {}
)

destination = package.get(
    "destination",
    {}
)


# ============================================================
# DESTINATION
# ============================================================

# For testing, use your authorized test number.
# Later this can come from the hospital/family configuration.

DESTINATION = "7757875121"


# ============================================================
# CREATE SMS
# ============================================================

MESSAGE = (
    "SAFEGUARD AI EMERGENCY - "
    "Accident detected - "
    "Rider: " + str(rider.get("name", "Unknown")) + " - "
    "Status: " + str(incident.get("rider_status", "Unknown")) + " - "
    "Severity: " + str(incident.get("severity_percent", "Unknown")) + "% "
    + str(incident.get("severity_level", "")) + " - "
    "GPS: " + str(location.get("latitude", "Unknown"))
    + "," + str(location.get("longitude", "Unknown")) + " - "
    "Hospital: " + str(destination.get("hospital_name", "Unknown")) + " - "
    "Impact: " + str(incident.get("impact_force_kn", "Unknown")) + " kN - "
    "Evidence: http://192.168.1.6:5000"
)


print()
print("Destination:")
print(DESTINATION)

print()
print("Emergency message:")
print(MESSAGE)


# ============================================================
# OPEN ANDROID SMS COMPOSER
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


print()
print("Opening Android SMS composer...")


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
    print("ADB ERROR:")
    print(error)

    raise SystemExit(1)


# ============================================================
# RESULT
# ============================================================

print()


if result.returncode == 0:

    print("✓ SMS composer command completed.")

else:

    print("⚠ ADB returned an error.")


if result.stdout:

    print()
    print("ADB output:")
    print(result.stdout)


if result.stderr:

    print()
    print("ADB message:")
    print(result.stderr)


print()
print("=" * 70)

print(
    "Check the Android phone."
)

print(
    "The emergency SMS should be prepared."
)

print(
    "DO NOT SEND until you verify the contents."
)

print("=" * 70)
