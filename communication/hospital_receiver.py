import os
import json
from datetime import datetime


class SafeGuardHospitalReceiver:

    def __init__(self):

        print()
        print("=" * 70)
        print("       SAFEGUARD AI - HOSPITAL EMERGENCY RECEIVER")
        print("=" * 70)

        self.project_root = os.path.dirname(
            os.path.dirname(
                os.path.abspath(__file__)
            )
        )

        self.inbox_folder = os.path.join(
            self.project_root,
            "communication",
            "hospital_inbox"
        )

        os.makedirs(
            self.inbox_folder,
            exist_ok=True
        )

        print("Hospital receiver: ONLINE")


    # ========================================================
    # RECEIVE EMERGENCY PACKAGE
    # ========================================================

    def receive_package(self, package_path):

        print()
        print("=" * 70)
        print("🚨 INCOMING EMERGENCY ALERT")
        print("=" * 70)


        # ----------------------------------------------------
        # Check package
        # ----------------------------------------------------

        if not os.path.exists(package_path):

            print()
            print("❌ Emergency package not found.")

            return False


        # ----------------------------------------------------
        # Read JSON
        # ----------------------------------------------------

        try:

            with open(
                package_path,
                "r",
                encoding="utf-8"
            ) as file:

                package = json.load(file)

        except Exception as error:

            print()
            print("❌ Could not read emergency package.")
            print(error)

            return False


        # ====================================================
        # EXTRACT INFORMATION
        # ====================================================

        destination = package.get(
            "destination",
            {}
        )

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

        evidence = package.get(
            "evidence",
            {}
        )


        # ====================================================
        # DISPLAY RECEIVED ALERT
        # ====================================================

        print()

        print("🚨 EMERGENCY RECEIVED")

        print()
        print("RIDER")
        print("-" * 50)

        print(
            "Name:",
            rider.get(
                "name",
                "Unknown"
            )
        )

        print(
            "Mobile:",
            rider.get(
                "phone",
                "Unknown"
            )
        )

        print(
            "Blood Group:",
            rider.get(
                "blood_group",
                "Unknown"
            )
        )

        print(
            "Family Contact:",
            rider.get(
                "family_contact",
                "Unknown"
            )
        )


        # ====================================================
        # INCIDENT
        # ====================================================

        print()
        print("INCIDENT")
        print("-" * 50)

        print(
            "Posture:",
            incident.get(
                "posture",
                "Unknown"
            )
        )

        print(
            "Movement:",
            incident.get(
                "movement",
                "Unknown"
            )
        )

        print(
            "Rider Status:",
            incident.get(
                "rider_status",
                "Unknown"
            )
        )


        # ====================================================
        # IMPACT
        # ====================================================

        print()
        print("IMPACT")
        print("-" * 50)

        print(
            "Speed:",
            incident.get(
                "speed_kmh",
                "Unknown"
            ),
            "km/h"
        )

        print(
            "Peak Acceleration:",
            incident.get(
                "peak_acceleration_g",
                "Unknown"
            ),
            "g"
        )

        print(
            "Impact Force:",
            incident.get(
                "impact_force_kn",
                "Unknown"
            ),
            "kN"
        )

        print(
            "Impact Duration:",
            incident.get(
                "impact_duration_sec",
                "Unknown"
            ),
            "sec"
        )

        print(
            "Vehicle Tilt:",
            incident.get(
                "vehicle_tilt_deg",
                "Unknown"
            ),
            "degrees"
        )


        # ====================================================
        # SEVERITY
        # ====================================================

        print()
        print("SEVERITY")
        print("-" * 50)

        print(
            "Severity:",
            incident.get(
                "severity_percent",
                "Unknown"
            ),
            "%"
        )

        print(
            "Severity Level:",
            incident.get(
                "severity_level",
                "Unknown"
            )
        )


        # ====================================================
        # LOCATION
        # ====================================================

        print()
        print("RIDER LOCATION")
        print("-" * 50)

        latitude = location.get(
            "latitude"
        )

        longitude = location.get(
            "longitude"
        )

        print(
            "Latitude:",
            latitude
        )

        print(
            "Longitude:",
            longitude
        )


        # ====================================================
        # EVIDENCE
        # ====================================================

        print()
        print("ACCIDENT EVIDENCE")
        print("-" * 50)

        print(
            "Photo:",
            evidence.get(
                "photo",
                "Not available"
            )
        )

        print(
            "Video:",
            evidence.get(
                "video",
                "Not available"
            )
        )


        # ====================================================
        # SAVE RECEIVED PACKAGE
        # ====================================================

        timestamp = datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )

        received_filename = (
            f"received_emergency_{timestamp}.json"
        )

        received_path = os.path.join(
            self.inbox_folder,
            received_filename
        )


        # Add receiver information

        package["receiver"] = {

            "received_at":
                datetime.now().isoformat(),

            "receiver":
                "SafeGuard Hospital Emergency Receiver",

            "status":
                "EMERGENCY RECEIVED"
        }


        try:

            with open(
                received_path,
                "w",
                encoding="utf-8"
            ) as file:

                json.dump(
                    package,
                    file,
                    indent=4
                )

        except Exception as error:

            print()
            print(
                "❌ Could not save received package."
            )

            print(error)

            return False


        # ====================================================
        # FINAL STATUS
        # ====================================================

        print()
        print("=" * 70)
        print("🚨 HOSPITAL RECEIVER STATUS")
        print("=" * 70)

        print()
        print("✓ Emergency package received")

        print("✓ Rider information received")

        print("✓ Impact information received")

        print("✓ Severity information received")

        print("✓ GPS location received")

        print("✓ Evidence references received")

        print()
        print(
            "📦 Received package saved:"
        )

        print(
            received_path
        )

        print()
        print(
            "STATUS: EMERGENCY RECEIVED"
        )

        print("=" * 70)


        return True


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    receiver = (
        SafeGuardHospitalReceiver()
    )


    # --------------------------------------------------------
    # Find latest emergency package
    # --------------------------------------------------------

    outbox_folder = os.path.join(
        os.path.dirname(
            os.path.abspath(__file__)
        ),
        "outbox"
    )


    if not os.path.exists(
        outbox_folder
    ):

        print()
        print(
            "❌ Communication outbox does not exist."
        )

        exit()


    packages = [

        os.path.join(
            outbox_folder,
            filename
        )

        for filename
        in os.listdir(
            outbox_folder
        )

        if (
            filename.startswith(
                "emergency_package_"
            )
            and
            filename.endswith(
                ".json"
            )
        )
    ]


    if not packages:

        print()
        print(
            "❌ No emergency packages found."
        )

        print(
            "Run emergency_communication.py first."
        )

        exit()


    # Latest package

    latest_package = max(
        packages,
        key=os.path.getmtime
    )


    print()
    print(
        "Loading latest emergency package:"
    )

    print(
        latest_package
    )


    # --------------------------------------------------------
    # Receive
    # --------------------------------------------------------

    receiver.receive_package(
        latest_package
    )
