import os
import requests


print("=" * 70)
print("       SAFEGUARD AI - FAST2SMS TEST")
print("=" * 70)


# ============================================================
# GET API KEY
# ============================================================

api_key = os.environ.get("SAFEGUARD_SMS_API_KEY")


if not api_key:

    print()
    print("❌ SAFEGUARD_SMS_API_KEY NOT FOUND")
    print()
    print("Run:")
    print('setx SAFEGUARD_SMS_API_KEY "YOUR_FAST2SMS_API_KEY"')
    print()
    exit()


print()
print("✓ Fast2SMS API key detected.")


# ============================================================
# TEST PHONE NUMBER
# ============================================================

phone_number = input(
    "\nEnter YOUR mobile number for the test SMS: "
).strip()


if not phone_number:

    print("❌ No phone number entered.")
    exit()


# ============================================================
# TEST MESSAGE
# ============================================================

message = (
    "SAFEGUARD AI TEST ALERT\n"
    "\n"
    "Emergency communication system test.\n"
    "No emergency has occurred.\n"
    "\n"
    "If you received this SMS, "
    "SafeGuard AI SMS transmission is working."
)


# ============================================================
# FAST2SMS
# ============================================================

url = "https://www.fast2sms.com/dev/bulkV2"


payload = {

    "route": "q",

    "message": message,

    "language": "english",

    "flash": 0,

    "numbers": phone_number
}


headers = {

    "authorization": api_key,

    "Content-Type": "application/json"
}


# ============================================================
# SEND
# ============================================================

print()
print("Sending test SMS...")
print("Destination:", phone_number)


try:

    response = requests.post(

        url,

        json=payload,

        headers=headers,

        timeout=15
    )


    print()
    print("HTTP STATUS:", response.status_code)

    print()
    print("API RESPONSE:")
    print(response.text)


    if response.ok:

        print()
        print("=" * 70)
        print("🟢 SMS REQUEST ACCEPTED")
        print("=" * 70)

    else:

        print()
        print("=" * 70)
        print("🔴 SMS REQUEST FAILED")
        print("=" * 70)


except requests.RequestException as error:

    print()
    print("=" * 70)
    print("❌ CONNECTION ERROR")
    print("=" * 70)

    print(error)
