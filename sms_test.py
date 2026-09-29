
import subprocess
import time


DEVICE = "192.168.1.2:40529"
PHONE = "+919876543210"

MESSAGE = "SafeGuard AI test alert: emergency detected."


def adb(*args):
    command = ["adb", "-s", DEVICE, *args]

    print(">", " ".join(command))

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
        timeout=10
    )

    if result.stdout.strip():
        print(result.stdout.strip())

    if result.stderr.strip():
        print(result.stderr.strip())

    return result


def check_device():
    result = adb("get-state")

    if result.returncode == 0 and result.stdout.strip() == "device":
        print("✓ ADB device connected")
        return True

    print("✗ ADB device unavailable")
    return False


def open_google_messages():
    print("\nOpening Google Messages...")

    # IMPORTANT:
    #
    # Each argument is passed separately to subprocess.
    # We DO NOT construct one large shell command.
    #
    # This prevents:
    #
    # SafeGuard AI
    #
    # from becoming:
    #
    # pkg=AI
    #
    # We also do not use:
    #
    # adb shell input text
    #
    # because your POCO blocks INJECT_EVENTS.

    result = adb(
        "shell",
        "am",
        "start",
        "-n",
        "com.google.android.apps.messaging/.ui.ConversationListActivity",
        "-a",
        "android.intent.action.SENDTO",
        "-d",
        f"smsto:{PHONE}",
        "--es",
        "sms_body",
        MESSAGE
    )

    if result.returncode != 0:
        print("\n✗ Google Messages failed to start")
        return False

    print("\n✓ Google Messages command completed")
    print(f"Recipient: {PHONE}")
    print(f"Message: {MESSAGE}")

    time.sleep(2)

    return True


if __name__ == "__main__":

    print("=" * 65)
    print("SAFEGUARD AI - GOOGLE MESSAGES TEST")
    print("=" * 65)

    if not check_device():
        raise SystemExit(1)

    time.sleep(1)

    if open_google_messages():

        print("\n" + "=" * 65)
        print("CHECK YOUR PHONE")
        print("=" * 65)

        print("Google Messages should now be open.")
        print()
        print("Recipient:")
        print(PHONE)
        print()
        print("Expected message:")
        print(MESSAGE)
        print()
        print("DO NOT press Send automatically.")
        print("If the message appears, YOU press Send manually.")
        print("=" * 65)
