
import os
import requests
from pathlib import Path
from dotenv import load_dotenv


class SafeGuardTextbeltSMS:

    def __init__(self):

        print()
        print("=" * 70)
        print("       SAFEGUARD AI - TEXTBELT SMS")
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
        # LOAD .ENV
        # ----------------------------------------------------

        env_path = self.project_root / ".env"

        load_dotenv(env_path)

        self.api_key = os.getenv(
            "TEXTBELT_API_KEY"
        )

        if not self.api_key:

            raise RuntimeError(
                "TEXTBELT_API_KEY is not configured in .env"
            )

        print()
        print("✓ Textbelt API key detected.")
        print("✓ Textbelt SMS system: ONLINE")


    # ========================================================
    # NORMALIZE INDIAN PHONE NUMBER
    # ========================================================

    def normalize_phone(
        self,
        phone_number
    ):

        phone = str(
            phone_number
        ).strip()

        # Remove spaces, hyphens and brackets
        phone = (
            phone
            .replace(" ", "")
            .replace("-", "")
            .replace("(", "")
            .replace(")", "")
        )

        # Indian number:
        # 9876543210
        #
        # becomes:
        # +919876543210

        if (
            len(phone) == 10
            and phone.isdigit()
        ):

            phone = "+91" + phone

        # 919876543210
        elif (
            len(phone) == 12
            and phone.startswith("91")
            and phone.isdigit()
        ):

            phone = "+" + phone

        # Already E.164
        elif (
            phone.startswith("+")
            and phone[1:].isdigit()
        ):

            pass

        else:

            raise ValueError(
                f"Invalid phone number: {phone_number}"
            )

        return phone


    # ========================================================
    # SEND SMS
    # ========================================================

    def send_sms(
        self,
        phone_number,
        message,
        test_mode=False
    ):

        print()
        print("=" * 70)
        print("       SAFEGUARD AI - TEXTBELT TRANSMISSION")
        print("=" * 70)

        # ----------------------------------------------------
        # PHONE
        # ----------------------------------------------------

        try:

            phone = self.normalize_phone(
                phone_number
            )

        except ValueError as error:

            print()
            print("❌ PHONE NUMBER ERROR")
            print(error)

            return {

                "status": "FAILED",

                "reason": str(error)
            }


        # ----------------------------------------------------
        # TEST MODE
        # ----------------------------------------------------

        api_key = self.api_key

        if test_mode:

            if not api_key.endswith("_test"):

                api_key = (
                    api_key + "_test"
                )

            print()
            print("🧪 TEST MODE ENABLED")
            print(
                "No SMS quota will be consumed."
            )


        # ----------------------------------------------------
        # API
        # ----------------------------------------------------

        url = (
            "https://textbelt.com/text"
        )


        payload = {

            "phone":
                phone,

            "message":
                message,

            "key":
                api_key
        }


        # ----------------------------------------------------
        # DISPLAY
        # ----------------------------------------------------

        print()
        print(
            "Destination:"
        )

        print(
            phone
        )

        print()
        print(
            "Message:"
        )

        print(
            message
        )

        print()
        print(
            "Sending request to Textbelt..."
        )


        # ----------------------------------------------------
        # REQUEST
        # ----------------------------------------------------

        try:

            response = requests.post(

                url,

                data=payload,

                timeout=20
            )


            print()
            print(
                "HTTP STATUS:",
                response.status_code
            )


            # ------------------------------------------------
            # JSON RESPONSE
            # ------------------------------------------------

            try:

                data = response.json()

            except ValueError:

                data = {

                    "success": False,

                    "error":
                        response.text
                }


            print()
            print(
                "TEXTBELT RESPONSE:"
            )

            print(
                data
            )


            # ------------------------------------------------
            # SUCCESS
            # ------------------------------------------------

            if data.get("success") is True:

                print()
                print(
                    "🟢 TEXTBELT REQUEST ACCEPTED"
                )

                return {

                    "status":
                        "SENT",

                    "phone":
                        phone,

                    "text_id":
                        data.get(
                            "textId"
                        ),

                    "quota_remaining":
                        data.get(
                            "quotaRemaining"
                        ),

                    "response":
                        data,

                    "test_mode":
                        test_mode
                }


            # ------------------------------------------------
            # FAILURE
            # ------------------------------------------------

            print()
            print(
                "🔴 TEXTBELT REQUEST FAILED"
            )

            return {

                "status":
                    "FAILED",

                "phone":
                    phone,

                "reason":
                    data.get(
                        "error",
                        "Unknown Textbelt error"
                    ),

                "response":
                    data,

                "test_mode":
                    test_mode
            }


        except requests.RequestException as error:

            print()
            print(
                "❌ TEXTBELT CONNECTION ERROR"
            )

            print(
                error
            )

            return {

                "status":
                    "FAILED",

                "reason":
                    str(error),

                "test_mode":
                    test_mode
            }


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("       SAFEGUARD AI - TEXTBELT TEST")
    print("=" * 70)


    try:

        sms = (
            SafeGuardTextbeltSMS()
        )


        # ----------------------------------------------------
        # PHONE
        # ----------------------------------------------------

        phone = input(
            "\nEnter YOUR mobile number for the test: "
        ).strip()


        # ----------------------------------------------------
        # TEST MESSAGE
        # ----------------------------------------------------

        message = (
    	    "SAFEGUARD AI EMERGENCY\n\n"
    	    "Rider: Test Rider\n"
    	    "Status: UNRESPONSIVE\n"
    	    "Severity: CRITICAL\n\n"
    	    "Hospital: Sai Hospital\n\n"
    	    "Location:\n"
    	    "17.685793,75.913897\n\n"
    	    "Photo Evidence:\n"
    	    "https://res.cloudinary.com/qbwmvgy9/image/upload/v1787968273/"
    	    "safeguard_ai/evidence/photos/"
    	    "accident_20260829_062510_hamne8.jpg\n\n"
    	    "Video Evidence:\n"
    	    "https://res.cloudinary.com/qbwmvgy9/video/upload/v1787968277/"
    	    "safeguard_ai/evidence/videos/"
    	    "accident_20260829_062510_hpd0pd.mp4\n\n"
    	    "Immediate medical assistance required."
	)

        # ----------------------------------------------------
        # TEST MODE
        # ----------------------------------------------------

        result = sms.send_sms(

            phone_number=phone,

            message=message,

            test_mode=False
        )


        # ----------------------------------------------------
        # RESULT
        # ----------------------------------------------------

        print()
        print("=" * 70)
        print("FINAL TEXTBELT TEST RESULT")
        print("=" * 70)

        print()

        print(
            "Status:",
            result.get("status")
        )

        print(
            "Phone:",
            result.get("phone")
        )

        print(
            "Text ID:",
            result.get("text_id")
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
        print("❌ TEXTBELT TEST FAILED")
        print("=" * 70)

        print()
        print(error)
