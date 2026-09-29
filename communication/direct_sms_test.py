
import os

import requests


# ============================================================
# SAFEGUARD AI - DIRECT SMS TEST
# ============================================================

API_KEY = os.getenv("SMSLOCAL_API_KEY", "")

ROUTE = "2"

SENDER_ID = ""

DLT_TEMPLATE_ID = ""

DESTINATION_NUMBER = os.getenv("SMS_TEST_PHONE_NUMBER", "YOUR_PHONE_NUMBER")


# ============================================================
# TEST MESSAGE
# ============================================================

MESSAGE = (
    "SAFEGUARD AI TEST ALERT. "
    "This is a communication system test. "
    "No emergency is active."
)


# ============================================================
# SEND SMS
# ============================================================

def send_sms():

    if not API_KEY:
        raise RuntimeError("SMSLOCAL_API_KEY is not configured")

    print()
    print("=" * 70)
    print("       SAFEGUARD AI - DIRECT SMS TEST")
    print("=" * 70)

    print()
    print("Destination:")
    print(DESTINATION_NUMBER)

    print()
    print("Sending SMS...")

    url = "https://app.smslocal.in/api/smsapi"

    params = {
        "key": API_KEY,
        "route": ROUTE,
        "sender": SENDER_ID,
        "number": DESTINATION_NUMBER,
        "sms": MESSAGE,
        "templateid": DLT_TEMPLATE_ID
    }

    try:

        response = requests.get(
            url,
            params=params,
            timeout=30
        )

        print()
        print("HTTP Status:")
        print(response.status_code)

        print()
        print("API Response:")
        print(response.text)

        print()
        print("=" * 70)

        if response.status_code == 200 and response.text.strip() == "100":

            print("✓ SMS REQUEST ACCEPTED")

        else:

            print("✗ SMS REQUEST NOT ACCEPTED")

        print("=" * 70)

    except requests.RequestException as error:

        print()
        print("=" * 70)
        print("SMS CONNECTION ERROR")
        print("=" * 70)

        print(error)


# ============================================================
# RUN
# ============================================================

if __name__ == "__main__":

    send_sms()
