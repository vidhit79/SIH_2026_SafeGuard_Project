
import os
import json
import requests

from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv

from communication.evidence_link_generator import (
    SafeGuardEvidenceLinkGenerator
)


# ============================================================
# SAFEGUARD AI
# EMERGENCY COMMUNICATION SYSTEM
#
# FLOW:
#
# Accident
#    ↓
# Evidence Upload
#    ↓
# Cloudinary HTTPS Links
#    ↓
# Emergency SMS
#    ↓
# Registered Emergency Contact
#    ↓
# Fast2SMS
#    ↓
# Communication Status
#
# ============================================================


class SafeGuardEmergencyCommunication:

    def __init__(self):

        print()
        print("=" * 70)
        print("       SAFEGUARD AI - EMERGENCY COMMUNICATION")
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
        # COMMUNICATION OUTBOX
        # ----------------------------------------------------

        self.communication_folder = (
            self.project_root
            / "communication"
            / "outbox"
        )

        self.communication_folder.mkdir(
            parents=True,
            exist_ok=True
        )

        # ----------------------------------------------------
        # LOAD .ENV
        # ----------------------------------------------------

        load_dotenv(
            self.project_root / ".env"
        )

        # ----------------------------------------------------
        # EVIDENCE LINK GENERATOR
        # ----------------------------------------------------

        try:

            self.evidence_generator = (
                SafeGuardEvidenceLinkGenerator()
            )

            print(
                "✓ Evidence link system: ONLINE"
            )

        except Exception as error:

            self.evidence_generator = None

            print(
                "⚠ Evidence link system unavailable."
            )

            print(error)

        # ----------------------------------------------------
        # SMS API
        # ----------------------------------------------------

        self.sms_api_key = os.getenv(
            "SAFEGUARD_SMS_API_KEY"
        )

        if self.sms_api_key:

            print(
                "✓ SMS API key detected."
            )

        else:

            print(
                "⚠ SMS API key not configured."
            )

        print()
        print(
            "Communication system: ONLINE"
        )


    # ========================================================
    # GET HOSPITAL CONTACT
    # ========================================================

    def get_hospital_contact(
        self,
        hospital
    ):

        phone = hospital.get(
            "phone"
        )

        if phone:

            return str(
                phone
            ).strip()


        contact_phone = hospital.get(
            "contact:phone"
        )

        if contact_phone:

            return str(
                contact_phone
            ).strip()


        contact_mobile = hospital.get(
            "contact:mobile"
        )

        if contact_mobile:

            return str(
                contact_mobile
            ).strip()


        return "Not available"


    # ========================================================
    # UPLOAD EVIDENCE
    # ========================================================

    def upload_evidence(
        self,
        photo_path,
        video_path
    ):

        print()
        print("=" * 70)
        print("       SAFEGUARD AI - EVIDENCE UPLOAD")
        print("=" * 70)

        if self.evidence_generator is None:

            print(
                "❌ Evidence generator unavailable."
            )

            return {

                "status":
                    "FAILED",

                "photo_url":
                    None,

                "video_url":
                    None
            }


        try:

            result = (
                self.evidence_generator.upload_evidence(

                    photo_path=photo_path,

                    video_path=video_path
                )
            )

            photo_url = None
            video_url = None

            if result:

                photo = result.get(
                    "photo",
                    {}
                )

                video = result.get(
                    "video",
                    {}
                )

                photo_url = photo.get(
                    "url"
                )

                video_url = video.get(
                    "url"
                )


            print()
            print("=" * 70)
            print("EVIDENCE LINK RESULT")
            print("=" * 70)

            print()
            print("Photo URL:")
            print(photo_url)

            print()
            print("Video URL:")
            print(video_url)

            print("=" * 70)


            if photo_url and video_url:

                status = "SUCCESS"

            elif photo_url or video_url:

                status = "PARTIAL"

            else:

                status = "FAILED"


            return {

                "status":
                    status,

                "photo_url":
                    photo_url,

                "video_url":
                    video_url
            }


        except Exception as error:

            print()
            print(
                "❌ Evidence upload failed."
            )

            print(error)

            return {

                "status":
                    "FAILED",

                "photo_url":
                    None,

                "video_url":
                    None,

                "reason":
                    str(error)
            }


    # ========================================================
    # CREATE SMS MESSAGE
    # ========================================================

    def create_sms_message(
        self,
        rider_name,
        rider_status,
        severity_level,
        latitude,
        longitude,
        hospital_name,
        photo_url,
        video_url
    ):

        message = (
            "SAFEGUARD AI EMERGENCY\n"
            f"Rider: {rider_name}\n"
            f"Status: {rider_status}\n"
            f"Severity: {severity_level}\n"
            f"Hospital: {hospital_name}\n"
            f"Location: {latitude},{longitude}\n"
            f"Photo: {photo_url or 'N/A'}\n"
            f"Video: {video_url or 'N/A'}\n"
            "Immediate medical assistance required."
        )

        return message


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
        # CHECK NUMBER
        # ----------------------------------------------------

        if not phone_number:

            print(
                "❌ No emergency contact number."
            )

            return {

                "status":
                    "FAILED",

                "reason":
                    "NO PHONE NUMBER"
            }


        phone_number = str(
            phone_number
        ).strip()


        if phone_number.lower() == "not available":

            print(
                "❌ Emergency contact number unavailable."
            )

            return {

                "status":
                    "FAILED",

                "reason":
                    "PHONE NUMBER NOT AVAILABLE"
            }


        # ----------------------------------------------------
        # CHECK API KEY
        # ----------------------------------------------------

        if not self.sms_api_key:

            print()
            print(
                "❌ Fast2SMS API key not configured."
            )

            print(
                "SMS was NOT sent."
            )

            return {

                "status":
                    "NOT CONFIGURED",

                "reason":
                    "SAFEGUARD_SMS_API_KEY NOT SET"
            }


        # ----------------------------------------------------
        # FAST2SMS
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
                phone_number
        }


        headers = {

            "authorization":
                self.sms_api_key,

            "Content-Type":
                "application/json"
        }


        # ----------------------------------------------------
        # SEND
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
                "HTTP STATUS:",
                response.status_code
            )


            print()
            print(
                "API RESPONSE:"
            )

            print(
                response.text
            )


            # ------------------------------------------------
            # SUCCESS
            # ------------------------------------------------

            if response.ok:

                print()
                print(
                    "🟢 SMS REQUEST ACCEPTED"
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
            # FAILURE
            # ------------------------------------------------

            print()
            print(
                "🔴 SMS REQUEST FAILED"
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
                "❌ SMS transmission error."
            )

            print(error)


            return {

                "status":
                    "FAILED",

                "reason":
                    str(error)
            }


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

        print()
        print("=" * 70)
        print("🚨 CREATING EMERGENCY COMMUNICATION PACKAGE")
        print("=" * 70)


        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )


        # ====================================================
        # HOSPITAL
        # ====================================================

        hospital_name = hospital.get(
            "name",
            "Unknown"
        )


        hospital_contact = (
            self.get_hospital_contact(
                hospital
            )
        )


        # ====================================================
        # EVIDENCE UPLOAD
        # ====================================================

        evidence_result = (
            self.upload_evidence(

                photo_path=photo_path,

                video_path=video_path
            )
        )


        photo_url = (
            evidence_result.get(
                "photo_url"
            )
        )


        video_url = (
            evidence_result.get(
                "video_url"
            )
        )


        evidence_status = (
            evidence_result.get(
                "status"
            )
        )


        # ====================================================
        # CREATE FULL EMERGENCY MESSAGE
        # ====================================================

        timestamp_readable = datetime.now().strftime(
            "%d-%m-%Y %H:%M:%S"
        )


        message = f"""
============================================================
              SAFEGUARD AI EMERGENCY
============================================================

EMERGENCY ALERT

Time:
{timestamp_readable}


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
{photo_url or "Upload failed"}

Video:
{video_url or "Upload failed"}


DESTINATION HOSPITAL
------------------------------------------------------------

Hospital:
{hospital_name}

Hospital Contact:
{hospital_contact}


============================================================
       IMMEDIATE MEDICAL ASSISTANCE REQUIRED
============================================================
"""


        # ====================================================
        # SMS MESSAGE
        # ====================================================

        sms_message = (
            self.create_sms_message(

                rider_name=rider_name,

                rider_status=rider_status,

                severity_level=severity_level,

                latitude=latitude,

                longitude=longitude,

                hospital_name=hospital_name,

                photo_url=photo_url,

                video_url=video_url
            )
        )


        # ====================================================
        # SEND SMS TO REGISTERED EMERGENCY CONTACT
        # ====================================================

        sms_result = (
            self.send_sms(

                phone_number=family_contact,

                message=sms_message
            )
        )


        sms_status = (
            sms_result.get(
                "status",
                "FAILED"
            )
        )


        if sms_status == "SENT":

            communication_status = (
                "SMS SENT"
            )

        else:

            communication_status = (
                sms_status
            )


        # ====================================================
        # SAVE MESSAGE FILE
        # ====================================================

        message_filename = (
            f"emergency_message_{timestamp}.txt"
        )


        message_path = (
            self.communication_folder
            / message_filename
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
        # CREATE JSON PACKAGE
        # ====================================================

        package = {

            "system":
                "SafeGuard AI",

            "created_at":
                datetime.now().isoformat(),


            "destination": {

                "hospital_name":
                    hospital_name,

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

                "upload_status":
                    evidence_status,

                "photo": {

                    "local_path":
                        str(photo_path)
                        if photo_path
                        else None,

                    "url":
                        photo_url
                },

                "video": {

                    "local_path":
                        str(video_path)
                        if video_path
                        else None,

                    "url":
                        video_url
                }
            },


            # ------------------------------------------------
            # MESSAGE
            # ------------------------------------------------

            "message_file":
                str(message_path),


            # ------------------------------------------------
            # SMS
            # ------------------------------------------------

            "sms": {

                "recipient":
                    family_contact,

                "message":
                    sms_message,

                "status":
                    sms_status,

                "http_status":
                    sms_result.get(
                        "http_status"
                    ),

                "api_response":
                    sms_result.get(
                        "response"
                    ),

                "reason":
                    sms_result.get(
                        "reason"
                    )
            },


            # ------------------------------------------------
            # COMMUNICATION
            # ------------------------------------------------

            "communication": {

                "destination":
                    hospital_name,

                "hospital_contact":
                    hospital_contact,

                "emergency_contact":
                    family_contact,

                "evidence_status":
                    evidence_status,

                "sms_status":
                    communication_status
            },


            # ------------------------------------------------
            # FINAL STATUS
            # ------------------------------------------------

            "status":
                communication_status
        }


        # ====================================================
        # SAVE JSON
        # ====================================================

        package_filename = (
            f"emergency_package_{timestamp}.json"
        )


        package_path = (
            self.communication_folder
            / package_filename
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
        # DISPLAY RESULT
        # ====================================================

        print()
        print("=" * 70)
        print("🚨 EMERGENCY COMMUNICATION RESULT")
        print("=" * 70)


        print()
        print(
            "Destination Hospital:"
        )

        print(
            hospital_name
        )


        print()
        print(
            "Registered Emergency Contact:"
        )

        print(
            family_contact
        )


        print()
        print(
            "Evidence Status:"
        )

        print(
            evidence_status
        )


        print()
        print(
            "Photo URL:"
        )

        print(
            photo_url
        )


        print()
        print(
            "Video URL:"
        )

        print(
            video_url
        )


        print()
        print(
            "SMS Status:"
        )

        print(
            communication_status
        )


        print()
        print(
            "Message saved:"
        )

        print(
            message_path
        )


        print()
        print(
            "Emergency package saved:"
        )

        print(
            package_path
        )


        print()
        print("=" * 70)


        return {

            "message":
                message,

            "message_path":
                str(message_path),

            "package_path":
                str(package_path),

            "hospital":
                hospital,

            "hospital_contact":
                hospital_contact,

            "emergency_contact":
                family_contact,

            "photo_url":
                photo_url,

            "video_url":
                video_url,

            "evidence_status":
                evidence_status,

            "sms_message":
                sms_message,

            "sms_result":
                sms_result,

            "sms_status":
                communication_status,

            "status":
                communication_status
        }


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("       SAFEGUARD AI - COMMUNICATION MODULE TEST")
    print("=" * 70)


    try:

        communication = (
            SafeGuardEmergencyCommunication()
        )


        # ----------------------------------------------------
        # TEST HOSPITAL
        # ----------------------------------------------------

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


        # ----------------------------------------------------
        # TEST FILES
        # ----------------------------------------------------

        photo_path = input(
            "\nEnter accident PHOTO path: "
        ).strip()


        video_path = input(
            "Enter accident VIDEO path: "
        ).strip()


        # ----------------------------------------------------
        # EMERGENCY CONTACT
        # ----------------------------------------------------

        family_contact = input(
            "Enter registered emergency contact number: "
        ).strip()


        # ----------------------------------------------------
        # CREATE PACKAGE + UPLOAD + SMS
        # ----------------------------------------------------

        result = (
            communication.create_emergency_package(

                hospital=test_hospital,

                rider_name="Test Rider",

                rider_phone="9876543210",

                blood_group="O+",

                family_contact=family_contact,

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

                photo_path=photo_path,

                video_path=video_path
            )
        )


        # ----------------------------------------------------
        # FINAL RESULT
        # ----------------------------------------------------

        print()
        print("=" * 70)
        print("FINAL COMMUNICATION RESULT")
        print("=" * 70)

        print()
        print(
            "Evidence Status:",
            result["evidence_status"]
        )

        print()
        print(
            "SMS Status:",
            result["sms_status"]
        )

        print()
        print(
            "Photo URL:",
            result["photo_url"]
        )

        print()
        print(
            "Video URL:",
            result["video_url"]
        )

        print()
        print(
            "Package:",
            result["package_path"]
        )

        print()
        print("=" * 70)


    except Exception as error:

        print()
        print("=" * 70)
        print("❌ COMMUNICATION SYSTEM FAILED")
        print("=" * 70)

        print()
        print(error)
