import os

import requests
from urllib.parse import quote


# ============================================================
# SAFEGUARD AI - SMSLOCAL TEST
# ============================================================

API_KEY = os.getenv("SMSLOCAL_API_KEY", "")

ROUTE = 2

SENDER_ID = 'ALERTS'

DLT_TEMPLATE_ID = ""

TEST_NUMBER = os.getenv("SMS_TEST_PHONE_NUMBER", "")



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

def send_test_sms():

    if not API_KEY:
        raise RuntimeError("SMSLOCAL_API_KEY is not configured")
    if not TEST_NUMBER:
        raise RuntimeError("SMS_TEST_PHONE_NUMBER is not configured")

    print()
    print("=" * 70)
    print("       SAFEGUARD AI - SMSLOCAL SMS TEST")
    print("=" * 70)

    print()
    print("Sending test SMS...")
    print("Destination:", TEST_NUMBER)

    url = "https://app.smslocal.in/api/smsapi"

    params = {
        "key": API_KEY,
        "route": ROUTE,
        "sender": SENDER_ID,
        "number": TEST_NUMBER,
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

        if response.ok:

            print()
            print("=" * 70)
            print("SMS REQUEST COMPLETED")
            print("=" * 70)

        else:

            print()
            print("=" * 70)
            print("SMS REQUEST FAILED")
            print("=" * 70)

    except requests.RequestException as error:

        print()
        print("=" * 70)
        print("SMS CONNECTION ERROR")
        print("=" * 70)

        print()
        print(error)


# ============================================================
# RUN TEST
# ============================================================

if __name__ == "__main__":

    send_test_sms()
