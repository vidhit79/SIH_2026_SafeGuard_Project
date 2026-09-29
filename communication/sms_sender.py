import os

from dotenv import load_dotenv
from twilio.rest import Client


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()


TWILIO_ACCOUNT_SID = os.getenv(
    "TWILIO_ACCOUNT_SID"
)

TWILIO_AUTH_TOKEN = os.getenv(
    "TWILIO_AUTH_TOKEN"
)

TWILIO_PHONE_NUMBER = os.getenv(
    "TWILIO_PHONE_NUMBER"
)

EMERGENCY_CONTACT_NUMBER = os.getenv(
    "EMERGENCY_CONTACT_NUMBER"
)


# ============================================================
# VALIDATION
# ============================================================

if not TWILIO_ACCOUNT_SID:
    raise RuntimeError(
        "TWILIO_ACCOUNT_SID missing from .env"
    )

if not TWILIO_AUTH_TOKEN:
    raise RuntimeError(
        "TWILIO_AUTH_TOKEN missing from .env"
    )

if not TWILIO_PHONE_NUMBER:
    raise RuntimeError(
        "TWILIO_PHONE_NUMBER missing from .env"
    )

if not EMERGENCY_CONTACT_NUMBER:
    raise RuntimeError(
        "EMERGENCY_CONTACT_NUMBER missing from .env"
    )


# ============================================================
# TWILIO CLIENT
# ============================================================

client = Client(
    TWILIO_ACCOUNT_SID,
    TWILIO_AUTH_TOKEN
)


# ============================================================
# SEND SMS
# ============================================================

def send_emergency_sms(
    evidence_url,
    latitude,
    longitude,
    hospital_name,
    hospital_distance,
    severity_level
):

    try:

        message_body = f"""
🚨 SAFEGUARD AI EMERGENCY ALERT 🚨

Possible accident detected.

Severity:
{severity_level}

Nearest Hospital:
{hospital_name}

Hospital Distance:
{hospital_distance} km

GPS Location:
{latitude}, {longitude}

Emergency Evidence:
{evidence_url}

Please respond immediately.
""".strip()


        print()
        print("=" * 70)
        print("SENDING EMERGENCY SMS...")
        print("=" * 70)


        message = client.messages.create(

            body=message_body,

            from_=TWILIO_PHONE_NUMBER,

            to=EMERGENCY_CONTACT_NUMBER

        )


        print(
            "SMS SENT SUCCESSFULLY"
        )

        print(
            "Message SID:",
            message.sid
        )


        return {

            "success": True,

            "sid":
                message.sid

        }


    except Exception as error:

        print()
        print(
            "SMS ERROR:"
        )

        print(error)


        return {

            "success": False,

            "error":
                str(error)

        }