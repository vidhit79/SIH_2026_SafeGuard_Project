
import os
import requests
from pathlib import Path
from dotenv import load_dotenv


class SafeGuardSMSProvider:

    def __init__(self):

        print()
        print("=" * 70)
        print("       SAFEGUARD AI - SMS PROVIDER")
        print("=" * 70)

        # ----------------------------------------------------
        # PROJECT ROOT
        # ----------------------------------------------------

        self.project_root = Path(
            os.path.dirname(
                os.path.dirname(
                    os.path.abspath(__file__)
                )
            )
        )

        # ----------------------------------------------------
        # LOAD ENVIRONMENT
        # ----------------------------------------------------

        load_dotenv(
            self.project_root / ".env"
        )

        self.provider = os.getenv(
            "SAFEGUARD_SMS_PROVIDER",
            "msg91"
        ).lower()

        self.msg91_authkey = os.getenv(
            "MSG91_AUTHKEY"
        )

        self.msg91_sender_id = os.getenv(
            "MSG91_SENDER_ID"
        )

        self.msg91_template_id = os.getenv(
            "MSG91_TEMPLATE_ID"
        )

        print()
        print(
            "Selected SMS provider:",
            self.provider.upper()
        )

        # ----------------------------------------------------
        # PROVIDER CHECK
        # ----------------------------------------------------

        if self.provider == "msg91":

            if not self.msg91_authkey:

                print(
                    "WARNING: MSG91_AUTHKEY is not configured."
                )

            else:

                print(
                    "✓ MSG91 API key detected."
                )

        else:

            print(
                "WARNING: Unknown SMS provider:",
                self.provider
            )

        print(
            "SMS provider system: ONLINE"
        )


    # ========================================================
    # NORMALIZE PHONE NUMBER
    # ========================================================

    def normalize_phone(
        self,
        phone_number
    ):

        phone = str(
            phone_number
        ).strip()

        phone = (
            phone
            .replace(" ", "")
            .replace("-", "")
            .replace("(", "")
            .replace(")", "")
        )

        # 9876543210
        if (
            len(phone) == 10
            and phone.isdigit()
        ):

            return "91" + phone

        # 919876543210
        if (
            len(phone) == 12
            and phone.startswith("91")
            and phone.isdigit()
        ):

            return phone

        # +919876543210
        if (
            phone.startswith("+91")
            and len(phone) == 13
            and phone[1:].isdigit()
        ):

            return phone[1:]

        raise ValueError(
            f"Invalid Indian mobile number: {phone_number}"
        )


    # ========================================================
    # SEND SMS
    # ========================================================

    def send_sms(
        self,
        phone_number,
        message
    ):

        print()
        print("=" * 70)
        print("       SAFEGUARD AI - SMS TRANSMISSION")
        print("=" * 70)

        # ----------------------------------------------------
        # NORMALIZE NUMBER
        # ----------------------------------------------------

        try:

            mobile = self.normalize_phone(
                phone_number
            )

        except ValueError as error:

            print()
            print(
                "❌ INVALID PHONE NUMBER"
            )

            print(
                error
            )

            return {

                "status":
                    "FAILED",

                "reason":
                    str(error)
            }


        # ----------------------------------------------------
        # MSG91
        # ----------------------------------------------------

        if self.provider == "msg91":

            return self._send_msg91(
                mobile,
                message
            )


        return {

            "status":
                "FAILED",

            "reason":
                "UNKNOWN SMS PROVIDER"
        }


    # ========================================================
    # MSG91 SEND
    # ========================================================

    def _send_msg91(
        self,
        mobile,
        message
    ):

        if not self.msg91_authkey:

            return {

                "status":
                    "NOT CONFIGURED",

                "reason":
                    "MSG91_AUTHKEY is missing"
            }


        print()
        print(
            "Provider: MSG91"
        )

        print(
            "Destination:",
            mobile
        )

        print()
        print(
            "Message:"
        )

        print(
            message
        )


        # ----------------------------------------------------
        # IMPORTANT
        #
        # MSG91's current Flow API requires a configured
        # template/flow. We therefore keep the template ID
        # in .env instead of hard-coding it.
        # ----------------------------------------------------

        if not self.msg91_template_id:

            print()
            print(
                "⚠ MSG91 template ID is not configured."
            )

            return {

                "status":
                    "NOT CONFIGURED",

                "reason":
                    "MSG91_TEMPLATE_ID is missing"
            }


        url = (
            "https://control.msg91.com/api/v5/flow"
        )


        headers = {

            "accept":
                "application/json",

            "authkey":
                self.msg91_authkey,

            "content-type":
                "application/json"
        }


        # ----------------------------------------------------
        # FLOW API BODY
        #
        # This is intentionally kept simple for now.
        # After your MSG91 template is created, we will
        # replace the variable names with the exact variables
        # from your approved template.
        # ----------------------------------------------------

        payload = {

            "template_id":
                self.msg91_template_id,

            "short_url":
                "0",

            "recipients": [

                {

                    "mobiles":
                        mobile,

                    "var1":
                        message

                }

            ]

        }


        try:

            print()
            print(
                "Sending SMS through MSG91..."
            )


            response = requests.post(

                url,

                headers=headers,

                json=payload,

                timeout=20
            )


            print()
            print(
                "HTTP STATUS:",
                response.status_code
            )


            print()
            print(
                "MSG91 RESPONSE:"
            )

            print(
                response.text
            )


            try:

                data = response.json()

            except ValueError:

                data = {
                    "raw_response":
                        response.text
                }


            if response.ok:

                print()
                print(
                    "🟢 SMS REQUEST ACCEPTED"
                )

                return {

                    "status":
                        "SENT",

                    "provider":
                        "MSG91",

                    "http_status":
                        response.status_code,

                    "response":
                        data,

                    "recipient":
                        mobile
                }


            print()
            print(
                "🔴 SMS REQUEST FAILED"
            )


            return {

                "status":
                    "FAILED",

                "provider":
                    "MSG91",

                "http_status":
                    response.status_code,

                "response":
                    data,

                "recipient":
                    mobile
            }


        except requests.RequestException as error:

            print()
            print(
                "❌ SMS CONNECTION ERROR"
            )

            print(
                error
            )


            return {

                "status":
                    "FAILED",

                "provider":
                    "MSG91",

                "reason":
                    str(error),

                "recipient":
                    mobile
            }


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("       SAFEGUARD AI - SMS PROVIDER TEST")
    print("=" * 70)


    try:

        sms = SafeGuardSMSProvider()


        phone = input(
            "\nEnter YOUR test mobile number: "
        ).strip()


        message = (
            "SafeGuard AI prototype test. "
            "Communication system test only. "
            "No emergency action is required."
        )


        result = sms.send_sms(

            phone_number=phone,

            message=message
        )


        print()
        print("=" * 70)
        print("FINAL SMS PROVIDER RESULT")
        print("=" * 70)

        print()
        print(
            "Status:",
            result.get("status")
        )

        print(
            "Provider:",
            result.get("provider")
        )

        print(
            "Recipient:",
            result.get("recipient")
        )

        print(
            "Reason:",
            result.get("reason")
        )

        print()
        print("=" * 70)


    except Exception as error:

        print()
        print("=" * 70)
        print("❌ SMS PROVIDER TEST FAILED")
        print("=" * 70)

        print()
        print(error)
