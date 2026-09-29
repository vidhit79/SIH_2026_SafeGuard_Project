
import os
import json
import requests
from datetime import datetime


class SafeGuardEmergencyCommunication:

    def __init__(self):

        print()
        print("=" * 70)
        print("       SAFEGUARD AI - EMERGENCY COMMUNICATION")
        print("=" * 70)

        self.project_root = os.path.dirname(
            os.path.dirname(
                os.path.abspath(__file__)
            )
        )

        self.communication_folder = os.path.join(
            self.project_root,
            "communication",
            "outbox"
        )

        os.makedirs(
            self.communication_folder,
            exist_ok=True
        )

        print("Communication system: ONLINE")


    # ========================================================
    # GET HOSPITAL CONTACT
    # ========================================================

    def get_hospital_contact(self, hospital):

        phone = hospital.get(
            "phone"
        )

        if phone:

            return str(phone).strip()


        contact_phone = hospital.get(
            "contact:phone"
        )

        if contact_phone:

            return str(contact_phone).strip()


        contact_mobile = hospital.get(
            "contact:mobile"
        )

        if contact_mobile:

            return str(contact_mobile).strip()


        return "Not available"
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
        print("SAFEGUARD AI - SMS TRANSMISSION")
        print("=" * 70)

        # ----------------------------------------------------
        # Check phone number
        # ----------------------------------------------------

        if not phone_number:

            print("WARNING: No phone number provided.")

            return {
                "status": "FAILED",
                "reason": "NO PHONE NUMBER"
            }


        if str(phone_number).strip().lower() == "not available":

            print("WARNING: Hospital phone number unavailable.")

            return {
                "status": "FAILED",
                "reason": "PHONE NUMBER NOT AVAILABLE"
            }


        # ----------------------------------------------------
        # Get SMS API key
        # ----------------------------------------------------

        api_key = os.environ.get(
            "SAFEGUARD_SMS_API_KEY"
        )


        if not api_key:

            print()
            print("WARNING: SMS API key is not configured.")
            print("SMS was NOT sent.")

            return {
                "status": "NOT CONFIGURED",
                "reason": "SAFEGUARD_SMS_API_KEY NOT SET"
            }


        # ----------------------------------------------------
        # Fast2SMS API
        # ----------------------------------------------------

        url = (
            "https://www.fast2sms.com/dev/bulkV2"
        )


        payload = {

            "route":
                "q",

            "message":
                message,

            "language":
                "english",

            "flash":
                0,

            "numbers":
                str(phone_number)
        }


        headers = {

            "authorization":
                api_key,

            "Content-Type":
                "application/json"
        }


        # ----------------------------------------------------
        # Send request
        # ----------------------------------------------------

        try:

            print()
            print(
                "Sending emergency SMS..."
            )

            print(
                "Destination:",
                phone_number
            )


            response = requests.post(

                url,

                json=payload,

                headers=headers,

                timeout=15
            )


            print()
            print(
                "SMS API HTTP Status:",
                response.status_code
            )


            # ------------------------------------------------
            # Successful API response
            # ------------------------------------------------

            if response.ok:

                print()
                print(
                    "SMS request accepted by API."
                )


                return {

                    "status":
                        "SENT",

                    "http_status":
                        response.status_code,

                    "response":
                        response.text
                }


            # ------------------------------------------------
            # API rejected request
            # ------------------------------------------------

            print()
            print(
                "WARNING: SMS API rejected the request."
            )

            print(
                response.text
            )


            return {

                "status":
                    "FAILED",

                "http_status":
                    response.status_code,

                "response":
                    response.text
            }


        except requests.RequestException as error:

            print()
            print(
                "ERROR: SMS transmission failed."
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
     # ========================================================
    # CREATE EMERGENCY MESSAGE
    # ========================================================

    def create_message(
        self,
        rider_name,
        rider_phone,
        blood_group,
        family_contact,
        latitude,
        longitude,
        posture,
        movement,
        speed,
        peak_acceleration,
        impact_duration,
        impact_force,
        vehicle_tilt,
        severity,
        severity_level,
        rider_status,
        photo_path,
        video_path
    ):

        timestamp = datetime.now().strftime(
            "%d-%m-%Y %H:%M:%S"
        )

        message = f"""
    def create_sms_message(
    	self,
    	rider_name,
    	rider_status,
    	severity_level,
    	latitude,
    	longitude,
    	hospital_name,
    	evidence_link
    ):

        message = (
       	  "SAFEGUARD AI EMERGENCY\n"
          f"Rider: {rider_name}\n"
          f"Status: {rider_status}\n"
          f"Severity: {severity_level}\n"
          f"Hospital: {hospital_name}\n"
          f"Location: {latitude},{longitude}\n"
          f"Evidence: {evidence_link}\n"
          "Immediate medical assistance required."
    )

    return message
# ====================================================
# SMS MESSAGE
# ====================================================

evidence_link = "https://example.com/safeguard-test"

sms_message = self.create_sms_message(

    rider_name=rider_name,

    rider_status=rider_status,

    severity_level=severity_level,

    latitude=latitude,

    longitude=longitude,

    hospital_name=hospital.get(
        "name",
        "Unknown"
    ),

    evidence_link=evidence_link
)
# ====================================================
# SEND SMS TO REGISTERED EMERGENCY CONTACT
# ====================================================

sms_result = self.send_sms(

    family_contact,

    sms_message
)

if sms_result["status"] == "SENT":

    communication_status = "SMS SENT"

else:

    communication_status = sms_result["status"]
============================================================
              SAFEGUARD AI EMERGENCY
============================================================

EMERGENCY ALERT

Time:
{timestamp}


RIDER INFORMATION
------------------------------------------------------------

Name:
{rider_name}

Mobile:
{rider_phone}

Blood Group:
{blood_group}

Family / Emergency Contact:
{family_contact}


INCIDENT INFORMATION
------------------------------------------------------------

Posture:
{posture}

Movement:
{movement}

Rider Status:
{rider_status}


IMPACT ANALYSIS
------------------------------------------------------------

Vehicle Speed:
{speed} km/h

Peak Acceleration:
{peak_acceleration} g

Impact Duration:
{impact_duration} sec

Impact Force:
{impact_force} kN

Vehicle Tilt:
{vehicle_tilt} degrees


INCIDENT SEVERITY
------------------------------------------------------------

Severity:
{severity}%

Severity Level:
{severity_level}


CURRENT GPS LOCATION
------------------------------------------------------------

Latitude:
{latitude}

Longitude:
{longitude}


ACCIDENT EVIDENCE
------------------------------------------------------------

Photo:
{photo_path}

Video:
{video_path}


============================================================
       IMMEDIATE MEDICAL ASSISTANCE REQUIRED
============================================================
"""

        return message


    # ========================================================
    # CREATE EMERGENCY PACKAGE
    # ========================================================

    def create_emergency_package(
        self,
        hospital,
        rider_name,
        rider_phone,
        blood_group,
        family_contact,
        latitude,
        longitude,
        posture,
        movement,
        speed,
        peak_acceleration,
        impact_duration,
        impact_force,
        vehicle_tilt,
        severity,
        severity_level,
        rider_status,
        photo_path,
        video_path
    ):

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )


        # ====================================================
        # HOSPITAL CONTACT
        # ====================================================

        hospital_contact = (
            self.get_hospital_contact(
                hospital
            )
        )


        # ====================================================
        # CREATE MESSAGE
        # ====================================================

        message = self.create_message(

            rider_name,
            rider_phone,
            blood_group,
            family_contact,

            latitude,
            longitude,

            posture,
            movement,

            speed,
            peak_acceleration,
            impact_duration,
            impact_force,
            vehicle_tilt,

            severity,
            severity_level,

            rider_status,

            photo_path,
            video_path
        )


        # ====================================================
        # SAVE MESSAGE
        # ====================================================

        message_filename = (
            f"emergency_message_{timestamp}.txt"
        )

        message_path = os.path.join(
            self.communication_folder,
            message_filename
        )


        with open(
            message_path,
            "w",
            encoding="utf-8"
        ) as file:

            file.write(
                message
            )


        # ====================================================
        # EMERGENCY PACKAGE
        # ====================================================

        package = {

            "system":
                "SafeGuard AI",

            "created_at":
                datetime.now().isoformat(),

            "destination": {

                "hospital_name":
                    hospital.get(
                        "name",
                        "Unknown"
                    ),

                "hospital_phone":
                    hospital_contact,

                "hospital_latitude":
                    hospital.get(
                        "latitude"
                    ),

                "hospital_longitude":
                    hospital.get(
                        "longitude"
                    ),

                "distance_km":
                    hospital.get(
                        "distance_km"
                    )
            },


            # ------------------------------------------------
            # RIDER
            # ------------------------------------------------

            "rider": {

                "name":
                    rider_name,

                "phone":
                    rider_phone,

                "blood_group":
                    blood_group,

                "family_contact":
                    family_contact
            },


            # ------------------------------------------------
            # INCIDENT
            # ------------------------------------------------

            "incident": {

                "posture":
                    posture,

                "movement":
                    movement,

                "rider_status":
                    rider_status,

                "speed_kmh":
                    speed,

                "peak_acceleration_g":
                    peak_acceleration,

                "impact_duration_sec":
                    impact_duration,

                "impact_force_kn":
                    impact_force,

                "vehicle_tilt_deg":
                    vehicle_tilt,

                "severity_percent":
                    severity,

                "severity_level":
                    severity_level
            },


            # ------------------------------------------------
            # GPS
            # ------------------------------------------------

            "location": {

                "latitude":
                    latitude,

                "longitude":
                    longitude
            },


            # ------------------------------------------------
            # EVIDENCE
            # ------------------------------------------------

            "evidence": {

                "photo":
                    photo_path,

                "video":
                    video_path
            },


            # ------------------------------------------------
            # MESSAGE
            # ------------------------------------------------

            "message_file":
                message_path,


            # ------------------------------------------------
            # COMMUNICATION STATUS
            # ------------------------------------------------

            "communication": {

                "destination":
                    hospital.get(
                        "name",
                        "Unknown"

                    ),

                "contact":
        family_contact,

    "hospital_contact":
        hospital_contact,

    "status":
        communication_status
            },


            "status":
                "READY TO SEND"
        }
	return {

    "message":
        message,

    "message_path":
        message_path,

    "package_path":
        package_path,

    "hospital":
        hospital,

    "hospital_contact":
        hospital_contact,

    "sms_recipient":
        family_contact,

    "sms_message":
        sms_message,

    "sms_result":
        sms_result,

    "status":
        communication_status
}

        # ====================================================
        # SAVE JSON PACKAGE
        # ====================================================

        package_filename = (
            f"emergency_package_{timestamp}.json"
        )

        package_path = os.path.join(
            self.communication_folder,
            package_filename
        )


        with open(
            package_path,
            "w",
            encoding="utf-8"
        ) as file:

            json.dump(
                package,
                file,
                indent=4,
                ensure_ascii=False
            )


        # ====================================================
        # DISPLAY
        # ====================================================

        print()
        print("=" * 70)
        print("🚨 EMERGENCY COMMUNICATION PACKAGE")
        print("=" * 70)


        print()
        print(
            "Destination Hospital:"
        )

        print(
            hospital.get(
                "name",
                "Unknown"
            )
        )


        print()
        print(
            "Hospital Contact:"
        )

        print(
            hospital_contact
        )


        print()
        print(
            "Communication Status:"
        )

        print(
            "READY TO SEND"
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
            "📄 Message saved:"
        )

        print(
            message_path
        )


        print()
        print(
            "📦 Emergency package saved:"
        )

        print(
            package_path
        )


        print()
        print(
            "Status: READY TO SEND"
        )

        print("=" * 70)


        return {

            "message":
                message,

            "message_path":
                message_path,

            "package_path":
                package_path,

            "hospital":
                hospital,

            "hospital_contact":
                hospital_contact,

            "status":
                "READY TO SEND"
        }


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    communication = (
        SafeGuardEmergencyCommunication()
    )


    # --------------------------------------------------------
    # TEST HOSPITAL
    # --------------------------------------------------------

    test_hospital = {

        "name":
            "Test Hospital",

        "phone":
            "Not available",

        "contact:phone":
            "",

        "contact:mobile":
            "",

        "latitude":
            17.685029,

        "longitude":
            75.911171,

        "distance_km":
            0.30
    }


    # --------------------------------------------------------
    # CREATE TEST PACKAGE
    # --------------------------------------------------------

    result = communication.create_emergency_package(

        hospital=test_hospital,

        rider_name="Test Rider",

        rider_phone="9876543210",

        blood_group="O+",

        family_contact="9876500000",

        latitude=17.685793,

        longitude=75.913897,

        posture="LYING",

        movement="NO MOVEMENT",

        speed=61.8,

        peak_acceleration=11.7,

        impact_duration=0.24,

        impact_force=6.8,

        vehicle_tilt=82.2,

        severity=75,

        severity_level="HIGH",

        rider_status="UNRESPONSIVE",

        photo_path=
            r"C:\Safe Guard AI\evidence\accident_test.jpg",

        video_path=
            r"C:\Safe Guard AI\evidence\accident_test.mp4"
    )


    print()
    print("=" * 70)
    print("Communication module test completed.")
    print("=" * 70)
