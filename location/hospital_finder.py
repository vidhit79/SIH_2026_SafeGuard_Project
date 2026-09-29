import math
import time
import requests
import sys
import os


# ============================================================
# ADD PROJECT ROOT TO PYTHON PATH
# ============================================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)


# ============================================================
# IMPORT SAFEGUARD SMS MODULE
# ============================================================

try:
    from safeguard_sms import send_safeguard_emergency
except ImportError as error:
    print()
    print("=" * 70)
    print("ERROR: safeguard_sms.py COULD NOT BE IMPORTED")
    print("=" * 70)
    print(error)
    print()
    print("Make sure safeguard_sms.py is located here:")
    print(PROJECT_ROOT)
    print()
    raise


# ============================================================
# SAFEGUARD AI HOSPITAL FINDER
# ============================================================

class SafeGuardHospitalFinder:
    """
    SafeGuard AI Healthcare Facility Finder

    PRIMARY SEARCH:
        Complete 60 KM radius.

    SEARCHED FACILITIES:
        - Hospitals
        - Clinics
        - Doctors / Medical Centres
        - Healthcare Centres

    PROCESS:
        1. Search complete 60 KM radius.
        2. Collect healthcare facilities.
        3. Remove duplicates.
        4. Calculate exact Haversine distance.
        5. Sort by distance.
        6. Select nearest healthcare facility.

    FALLBACK:
        If absolutely nothing is found within 60 KM,
        search up to 100 KM.
    """

    # ========================================================
    # OVERPASS SERVERS
    # ========================================================

    OVERPASS_SERVERS = [
        "https://overpass-api.de/api/interpreter",
        "https://overpass.kumi.systems/api/interpreter",
        "https://overpass.private.coffee/api/interpreter",
    ]

    # ========================================================
    # SEARCH SETTINGS
    # ========================================================

    SEARCH_RADIUS = 60000       # 60 KM
    FALLBACK_RADIUS = 100000    # 100 KM

    REQUEST_TIMEOUT = 90

    # ========================================================
    # INITIALIZATION
    # ========================================================

    def __init__(self):

        self.hospitals = []

        self.all_facilities = []

        self.nearest_hospital = None

        self.search_completed = False

        self.last_search_radius = None

        self.search_status = "NOT_STARTED"

    # ========================================================
    # HAVERSINE DISTANCE
    # ========================================================

    @staticmethod
    def calculate_distance(
        lat1,
        lon1,
        lat2,
        lon2
    ):
        """
        Calculate distance between two GPS coordinates.

        Returns:
            Distance in kilometres.
        """

        earth_radius = 6371.0

        lat1 = math.radians(float(lat1))
        lon1 = math.radians(float(lon1))

        lat2 = math.radians(float(lat2))
        lon2 = math.radians(float(lon2))

        dlat = lat2 - lat1
        dlon = lon2 - lon1

        a = (
            math.sin(dlat / 2) ** 2
            +
            math.cos(lat1)
            * math.cos(lat2)
            * math.sin(dlon / 2) ** 2
        )

        a = max(
            0.0,
            min(1.0, a)
        )

        c = 2 * math.atan2(
            math.sqrt(a),
            math.sqrt(1 - a)
        )

        return earth_radius * c

    # ========================================================
    # BUILD OVERPASS QUERY
    # ========================================================

    def build_query(
        self,
        latitude,
        longitude,
        radius
    ):
        """
        Search OpenStreetMap for healthcare facilities.
        """

        query = f"""
[out:json][timeout:80];

(
    nwr(
        around:{radius},
        {latitude},
        {longitude}
    )["amenity"="hospital"];

    nwr(
        around:{radius},
        {latitude},
        {longitude}
    )["amenity"="clinic"];

    nwr(
        around:{radius},
        {latitude},
        {longitude}
    )["amenity"="doctors"];

    nwr(
        around:{radius},
        {latitude},
        {longitude}
    )["healthcare"="hospital"];

    nwr(
        around:{radius},
        {latitude},
        {longitude}
    )["healthcare"="clinic"];

    nwr(
        around:{radius},
        {latitude},
        {longitude}
    )["healthcare"="centre"];

    nwr(
        around:{radius},
        {latitude},
        {longitude}
    )["healthcare"="center"];

    nwr(
        around:{radius},
        {latitude},
        {longitude}
    )["healthcare"="doctor"];

    nwr(
        around:{radius},
        {latitude},
        {longitude}
    )["healthcare"="medical_centre"];

);

out center tags;
"""

        return query

    # ========================================================
    # GET ELEMENT COORDINATES
    # ========================================================

    @staticmethod
    def get_element_coordinates(element):
        """
        Get coordinates from OSM node, way or relation.
        """

        # ----------------------------------------------------
        # NODE
        # ----------------------------------------------------

        if (
            "lat" in element
            and
            "lon" in element
        ):

            try:

                return (
                    float(element["lat"]),
                    float(element["lon"])
                )

            except (
                TypeError,
                ValueError
            ):

                return None

        # ----------------------------------------------------
        # WAY / RELATION
        # ----------------------------------------------------

        center = element.get("center")

        if center:

            if (
                "lat" in center
                and
                "lon" in center
            ):

                try:

                    return (
                        float(center["lat"]),
                        float(center["lon"])
                    )

                except (
                    TypeError,
                    ValueError
                ):

                    return None

        return None

    # ========================================================
    # DETERMINE FACILITY TYPE
    # ========================================================

    @staticmethod
    def determine_facility_type(tags):

        amenity = str(
            tags.get(
                "amenity",
                ""
            )
        ).lower().strip()

        healthcare = str(
            tags.get(
                "healthcare",
                ""
            )
        ).lower().strip()

        # ----------------------------------------------------
        # HOSPITAL
        # ----------------------------------------------------

        if (
            amenity == "hospital"
            or
            healthcare == "hospital"
        ):

            return "HOSPITAL"

        # ----------------------------------------------------
        # CLINIC
        # ----------------------------------------------------

        if (
            amenity == "clinic"
            or
            healthcare == "clinic"
        ):

            return "CLINIC"

        # ----------------------------------------------------
        # DOCTOR / MEDICAL CENTRE
        # ----------------------------------------------------

        if (
            amenity == "doctors"
            or
            healthcare in [
                "doctor",
                "medical_centre"
            ]
        ):

            return "DOCTOR / MEDICAL CENTRE"

        # ----------------------------------------------------
        # HEALTHCARE CENTRE
        # ----------------------------------------------------

        if healthcare in [
            "centre",
            "center"
        ]:

            return "HEALTHCARE CENTRE"

        return "HEALTHCARE FACILITY"

    # ========================================================
    # NORMALIZE OSM FACILITY
    # ========================================================

    def normalize_facility(
        self,
        element,
        accident_latitude,
        accident_longitude
    ):

        tags = element.get(
            "tags",
            {}
        )

        coordinates = self.get_element_coordinates(
            element
        )

        if coordinates is None:
            return None

        latitude, longitude = coordinates

        # ----------------------------------------------------
        # NAME
        # ----------------------------------------------------

        name = (
            tags.get("name")
            or
            tags.get("official_name")
            or
            tags.get("short_name")
            or
            "Unnamed Healthcare Facility"
        )

        # ----------------------------------------------------
        # DISTANCE
        # ----------------------------------------------------

        distance_km = self.calculate_distance(
            accident_latitude,
            accident_longitude,
            latitude,
            longitude
        )

        # ----------------------------------------------------
        # PHONE
        # ----------------------------------------------------

        phone = (
            tags.get("phone")
            or
            tags.get("contact:phone")
            or
            tags.get("mobile")
            or
            tags.get("contact:mobile")
            or
            "Not available"
        )

        # ----------------------------------------------------
        # WEBSITE
        # ----------------------------------------------------

        website = (
            tags.get("website")
            or
            tags.get("contact:website")
            or
            "Not available"
        )

        # ----------------------------------------------------
        # ADDRESS
        # ----------------------------------------------------

        address_parts = []

        address_keys = [
            "addr:housenumber",
            "addr:street",
            "addr:place",
            "addr:suburb",
            "addr:neighbourhood",
            "addr:city",
            "addr:town",
            "addr:village",
            "addr:district",
            "addr:state",
            "addr:postcode"
        ]

        for key in address_keys:

            value = tags.get(key)

            if value:

                address_parts.append(
                    str(value)
                )

        address = ", ".join(
            address_parts
        )

        if not address:

            address = "Address not available"

        # ----------------------------------------------------
        # FACILITY TYPE
        # ----------------------------------------------------

        facility_type = (
            self.determine_facility_type(
                tags
            )
        )

        # ----------------------------------------------------
        # EMERGENCY
        # ----------------------------------------------------

        emergency = tags.get(
            "emergency",
            "unknown"
        )

        # ----------------------------------------------------
        # SPECIALITY
        # ----------------------------------------------------

        speciality = (
            tags.get(
                "healthcare:speciality"
            )
            or
            tags.get(
                "healthcare:specialty"
            )
            or
            "Not specified"
        )

        # ----------------------------------------------------
        # OPENING HOURS
        # ----------------------------------------------------

        opening_hours = tags.get(
            "opening_hours",
            "Not available"
        )

        # ----------------------------------------------------
        # RETURN
        # ----------------------------------------------------

        return {

            "name": name,

            "type": facility_type,

            "phone": phone,

            "website": website,

            "address": address,

            "latitude": latitude,

            "longitude": longitude,

            "distance_km": distance_km,

            "emergency": emergency,

            "speciality": speciality,

            "opening_hours": opening_hours,

            "osm_type": element.get(
                "type"
            ),

            "osm_id": element.get(
                "id"
            ),

            "tags": tags
        }

    # ========================================================
    # REMOVE DUPLICATES
    # ========================================================

    @staticmethod
    def remove_duplicates(
        facilities
    ):

        unique = {}

        for facility in facilities:

            key = (
                facility.get("osm_type"),
                facility.get("osm_id")
            )

            if key not in unique:

                unique[key] = facility

        return list(
            unique.values()
        )

    # ========================================================
    # SEARCH ONE RADIUS
    # ========================================================

    def search_radius(
        self,
        latitude,
        longitude,
        radius
    ):

        query = self.build_query(
            latitude,
            longitude,
            radius
        )

        print()
        print("=" * 70)

        print(
            f"SEARCHING COMPLETE "
            f"{radius / 1000:.0f} KM RANGE"
        )

        print("=" * 70)

        last_error = None

        # ----------------------------------------------------
        # TRY OVERPASS SERVERS
        # ----------------------------------------------------

        for server in self.OVERPASS_SERVERS:

            print()
            print(
                "Trying Overpass server:"
            )

            print(server)

            try:

                headers = {
                    "User-Agent":
                    "SafeGuard-AI/1.0 "
                    "(emergency healthcare search)"
                }

                response = requests.post(
                    server,
                    data=query.encode("utf-8"),
                    headers=headers,
                    timeout=self.REQUEST_TIMEOUT
                )

                response.raise_for_status()

                data = response.json()

                elements = data.get(
                    "elements",
                    []
                )

                print()
                print(
                    "✓ Overpass request successful."
                )

                print(
                    f"OSM objects returned: "
                    f"{len(elements)}"
                )

                facilities = []

                # ------------------------------------------------
                # PROCESS OSM OBJECTS
                # ------------------------------------------------

                for element in elements:

                    facility = (
                        self.normalize_facility(
                            element,
                            latitude,
                            longitude
                        )
                    )

                    if facility:

                        facilities.append(
                            facility
                        )

                print(
                    f"✓ Healthcare facilities "
                    f"processed: {len(facilities)}"
                )

                return facilities

            except Exception as error:

                last_error = error

                print()
                print(
                    "⚠ Overpass server failed:"
                )

                print(server)

                print(error)

                continue

        # ----------------------------------------------------
        # ALL SERVERS FAILED
        # ----------------------------------------------------

        print()
        print(
            "❌ ALL OVERPASS SERVERS FAILED."
        )

        if last_error:

            print(
                "Last error:"
            )

            print(last_error)

        return []

    # ========================================================
    # MAIN HEALTHCARE SEARCH
    # ========================================================

    def search_hospitals(
        self,
        latitude,
        longitude,
        radius=None
    ):
        """
        Search for healthcare facilities.

        The supplied radius is intentionally ignored.

        Primary:
            60 KM

        Fallback:
            100 KM only if 60 KM returns nothing.
        """

        # ====================================================
        # RESET STATE
        # ====================================================

        self.hospitals = []

        self.all_facilities = []

        self.nearest_hospital = None

        self.search_completed = False

        self.last_search_radius = None

        self.search_status = "SEARCHING"

        # ====================================================
        # HEADER
        # ====================================================

        print()
        print("=" * 70)

        print(
            "SAFEGUARD AI - HEALTHCARE FACILITY SEARCH"
        )

        print("=" * 70)

        print(
            f"Accident latitude : {latitude}"
        )

        print(
            f"Accident longitude: {longitude}"
        )

        print()
        print(
            "Healthcare categories:"
        )

        print(
            "✓ Hospitals"
        )

        print(
            "✓ Clinics"
        )

        print(
            "✓ Doctors / Medical Centres"
        )

        print(
            "✓ Healthcare Centres"
        )

        print()
        print(
            "PRIMARY SEARCH RANGE: 60 KM"
        )

        print(
            "The complete 60 KM area is searched directly."
        )

        # ====================================================
        # PRIMARY 60 KM SEARCH
        # ====================================================

        self.last_search_radius = (
            self.SEARCH_RADIUS
        )

        facilities = self.search_radius(
            latitude,
            longitude,
            self.SEARCH_RADIUS
        )

        # ====================================================
        # 60 KM RESULTS
        # ====================================================

        if facilities:

            print()
            print(
                f"✓ {len(facilities)} "
                f"healthcare facilities found "
                f"inside 60 KM."
            )

            self.all_facilities.extend(
                facilities
            )

        # ====================================================
        # FALLBACK 100 KM
        # ====================================================

        else:

            print()
            print(
                "⚠ NO HEALTHCARE FACILITY FOUND "
                "IN THE COMPLETE 60 KM RANGE."
            )

            print()
            print(
                "Activating fallback search..."
            )

            print(
                "Fallback range: 100 KM"
            )

            self.last_search_radius = (
                self.FALLBACK_RADIUS
            )

            fallback_facilities = (
                self.search_radius(
                    latitude,
                    longitude,
                    self.FALLBACK_RADIUS
                )
            )

            if fallback_facilities:

                print()
                print(
                    f"✓ {len(fallback_facilities)} "
                    f"healthcare facilities found "
                    f"in fallback range."
                )

                self.all_facilities.extend(
                    fallback_facilities
                )

            else:

                print()
                print(
                    "❌ NO HEALTHCARE FACILITY FOUND "
                    "IN FALLBACK RANGE."
                )

        # ====================================================
        # REMOVE DUPLICATES
        # ====================================================

        self.all_facilities = (
            self.remove_duplicates(
                self.all_facilities
            )
        )

        # ====================================================
        # RECALCULATE DISTANCES
        # ====================================================

        for facility in self.all_facilities:

            facility["distance_km"] = (
                self.calculate_distance(
                    latitude,
                    longitude,
                    facility["latitude"],
                    facility["longitude"]
                )
            )

        # ====================================================
        # SORT BY DISTANCE
        # ====================================================

        self.all_facilities.sort(
            key=lambda facility:
            facility["distance_km"]
        )

        # ====================================================
        # KEEP HOSPITALS SEPARATELY
        # ====================================================

        self.hospitals = [

            facility

            for facility
            in self.all_facilities

            if facility["type"] == "HOSPITAL"

        ]

        # ====================================================
        # SELECT NEAREST FACILITY
        # ====================================================

        if self.all_facilities:

            self.nearest_hospital = (
                self.all_facilities[0]
            )

            self.search_status = "SUCCESS"

            print()
            print("=" * 70)

            print(
                "🚑 NEAREST HEALTHCARE FACILITY SELECTED"
            )

            print("=" * 70)

            print(
                "Name:",
                self.nearest_hospital["name"]
            )

            print(
                "Type:",
                self.nearest_hospital["type"]
            )

            print(
                "Distance:",
                f"{self.nearest_hospital['distance_km']:.2f} KM"
            )

            print(
                "Phone:",
                self.nearest_hospital["phone"]
            )

            print(
                "Address:",
                self.nearest_hospital["address"]
            )

            print(
                "Coordinates:",
                self.nearest_hospital["latitude"],
                self.nearest_hospital["longitude"]
            )

            print(
                "Website:",
                self.nearest_hospital["website"]
            )

            print(
                "Emergency:",
                self.nearest_hospital["emergency"]
            )

        # ====================================================
        # NOTHING FOUND
        # ====================================================

        else:

            self.search_status = "NOT_FOUND"

            print()
            print("=" * 70)

            print(
                "❌ NO MAPPED HEALTHCARE FACILITY FOUND"
            )

            print("=" * 70)

        # ====================================================
        # SEARCH ANALYSIS
        # ====================================================

        self.search_completed = True

        print()
        print("=" * 70)

        print(
            "HEALTHCARE SEARCH ANALYSIS COMPLETE"
        )

        print("=" * 70)

        print(
            f"Total unique facilities analyzed: "
            f"{len(self.all_facilities)}"
        )

        print(
            f"Hospitals: "
            f"{len(self.hospitals)}"
        )

        clinics = [

            facility

            for facility
            in self.all_facilities

            if facility["type"] == "CLINIC"

        ]

        doctors = [

            facility

            for facility
            in self.all_facilities

            if facility["type"]
            == "DOCTOR / MEDICAL CENTRE"

        ]

        centres = [

            facility

            for facility
            in self.all_facilities

            if facility["type"]
            == "HEALTHCARE CENTRE"

        ]

        print(
            f"Clinics: {len(clinics)}"
        )

        print(
            f"Doctors / Medical Centres: "
            f"{len(doctors)}"
        )

        print(
            f"Healthcare Centres: "
            f"{len(centres)}"
        )

        # ====================================================
        # TOP 10
        # ====================================================

        if self.all_facilities:

            print()
            print(
                "TOP 10 NEAREST HEALTHCARE FACILITIES:"
            )

            print("-" * 70)

            for index, facility in enumerate(
                self.all_facilities[:10],
                start=1
            ):

                print(
                    f"{index:02d}. "
                    f"{facility['name']} | "
                    f"{facility['type']} | "
                    f"{facility['distance_km']:.2f} KM | "
                    f"{facility['phone']}"
                )

        print()
        print("=" * 70)

        return self.all_facilities

    # ========================================================
    # GET NEAREST FACILITY
    # ========================================================

    def get_nearest_hospital(self):

        return self.nearest_hospital

    # ========================================================
    # GET ALL FACILITIES
    # ========================================================

    def get_all_facilities(self):

        return self.all_facilities

    # ========================================================
    # GET HOSPITALS ONLY
    # ========================================================

    def get_hospitals(self):

        return self.hospitals

    # ========================================================
    # GET SEARCH STATUS
    # ========================================================

    def get_search_status(self):

        return self.search_status


# ================================================================
# BUILD EMERGENCY DATA
# ================================================================

def build_emergency_data(
    finder,
    latitude,
    longitude
):
    """
    Convert the selected healthcare facility and
    accident information into the dictionary expected
    by safeguard_sms.py.
    """

    nearest = finder.get_nearest_hospital()

    if not nearest:

        return None

    emergency_data = {

        # ----------------------------------------------------
        # ACCIDENT TIME
        # ----------------------------------------------------

        "timestamp":
            time.strftime(
                "%d-%b-%Y %H:%M:%S"
            ),

        # ----------------------------------------------------
        # RIDER INFORMATION
        # ----------------------------------------------------

        "rider_name":
            "Test Rider",

        "rider_phone":
            "9876543210",

        "blood_group":
            "O+",

        # ----------------------------------------------------
        # AI ANALYSIS
        # ----------------------------------------------------

        "posture":
            "LYING",

        "movement":
            "NO MOVEMENT",

        "confidence":
            0.91,

        # ----------------------------------------------------
        # VEHICLE / IMPACT
        # ----------------------------------------------------

        "vehicle_speed":
            65.0,

        "peak_acceleration":
            11.5,

        "impact_duration":
            0.18,

        "impact_force":
            9.2,

        "vehicle_tilt":
            72.5,

        # ----------------------------------------------------
        # SEVERITY
        # ----------------------------------------------------

        "severity_score":
            85,

        "severity_level":
            "CRITICAL",

        # ----------------------------------------------------
        # ACCIDENT GPS
        # ----------------------------------------------------

        "latitude":
            latitude,

        "longitude":
            longitude,

        # ----------------------------------------------------
        # SELECTED HEALTHCARE FACILITY
        # ----------------------------------------------------

        "hospital_name":
            nearest["name"],

        "hospital_phone":
            nearest["phone"],

        "hospital_distance":
            round(
                nearest["distance_km"],
                2
            ),

        # ----------------------------------------------------
        # EVIDENCE
        # ----------------------------------------------------

        "photo_url":
            "",

        "video_url":
            "",

        "photo_path":
            "",

        "video_path":
            "",

        # ----------------------------------------------------
        # COMMUNICATION
        # ----------------------------------------------------

        "communication_status":
            "READY"
    }

    return emergency_data


# ================================================================
# OPEN PHONE SMS COMPOSER
# ================================================================

def open_safeguard_sms(
    finder,
    latitude,
    longitude
):
    """
    Open the Android SMS composer using the nearest
    healthcare facility information.
    """

    nearest = finder.get_nearest_hospital()

    if not nearest:

        print()
        print(
            "❌ SMS NOT STARTED."
        )

        print(
            "No healthcare facility was found."
        )

        return False

    hospital_phone = str(
        nearest.get(
            "phone",
            ""
        )
    ).strip()

    # ----------------------------------------------------
    # CHECK PHONE NUMBER
    # ----------------------------------------------------

    if (
        not hospital_phone
        or
        hospital_phone.lower()
        in [
            "not available",
            "unknown"
        ]
    ):

        print()
        print("=" * 70)

        print(
            "⚠ SMS NOT OPENED"
        )

        print("=" * 70)

        print(
            "Selected facility:",
            nearest["name"]
        )

        print(
            "Reason:"
        )

        print(
            "The healthcare facility does not have "
            "a phone number mapped in OpenStreetMap."
        )

        print()
        print(
            "You can still see the selected facility "
            "information above."
        )

        return False

    # ----------------------------------------------------
    # BUILD COMPLETE EMERGENCY DATA
    # ----------------------------------------------------

    emergency_data = build_emergency_data(
        finder,
        latitude,
        longitude
    )

    if emergency_data is None:

        print(
            "❌ Could not build emergency data."
        )

        return False

    # ----------------------------------------------------
    # DISPLAY COMMUNICATION INFORMATION
    # ----------------------------------------------------

    print()
    print("=" * 70)

    print(
        "SAFEGUARD AI - SMS COMMUNICATION"
    )

    print("=" * 70)

    print(
        "Selected facility:",
        emergency_data["hospital_name"]
    )

    print(
        "Hospital phone:",
        emergency_data["hospital_phone"]
    )

    print(
        "Distance:",
        emergency_data["hospital_distance"],
        "KM"
    )

    print()
    print(
        "Preparing complete SafeGuard emergency message..."
    )

    # ----------------------------------------------------
    # CALL safeguard_sms.py
    # ----------------------------------------------------

    sms_result = send_safeguard_emergency(
        emergency_data
    )

    # ----------------------------------------------------
    # RESULT
    # ----------------------------------------------------

    if sms_result:

        print()
        print("=" * 70)

        print(
            "✅ SMS COMPOSER OPENED SUCCESSFULLY"
        )

        print("=" * 70)

        print(
            "The hospital number was passed to the phone."
        )

        print(
            "The complete SafeGuard emergency message "
            "was passed to the SMS text box."
        )

        print()
        print(
            "⚠ Please review the message and press SEND "
            "on the phone."
        )

        return True

    print()
    print("=" * 70)

    print(
        "❌ FAILED TO OPEN PHONE SMS COMPOSER"
    )

    print("=" * 70)

    return False


# ================================================================
# DIRECT TEST
# ================================================================

if __name__ == "__main__":

    print()
    print("=" * 70)

    print(
        "SAFEGUARD AI - HEALTHCARE FINDER TEST"
    )

    print("=" * 70)

    # ------------------------------------------------------------
    # TEST GPS
    # ------------------------------------------------------------

    test_latitude = 17.71968011687778

    test_longitude = 75.91861768356094

    print()
    print(
        "Test accident coordinates:"
    )

    print(
        "Latitude :",
        test_latitude
    )

    print(
        "Longitude:",
        test_longitude
    )

    # ------------------------------------------------------------
    # CREATE FINDER
    # ------------------------------------------------------------

    finder = SafeGuardHospitalFinder()

    # ------------------------------------------------------------
    # SEARCH
    # ------------------------------------------------------------

    facilities = finder.search_hospitals(
        test_latitude,
        test_longitude
    )

    # ------------------------------------------------------------
    # GET NEAREST
    # ------------------------------------------------------------

    nearest = finder.get_nearest_hospital()

    print()

    # ============================================================
    # RESULT
    # ============================================================

    if nearest:

        print("=" * 70)

        print(
            "FINAL SELECTED FACILITY"
        )

        print("=" * 70)

        print(
            "Name:",
            nearest["name"]
        )

        print(
            "Type:",
            nearest["type"]
        )

        print(
            "Distance:",
            f"{nearest['distance_km']:.2f} KM"
        )

        print(
            "Phone:",
            nearest["phone"]
        )

        print(
            "Address:",
            nearest["address"]
        )

        print(
            "Latitude:",
            nearest["latitude"]
        )

        print(
            "Longitude:",
            nearest["longitude"]
        )

        print(
            "Website:",
            nearest["website"]
        )

        print(
            "Emergency:",
            nearest["emergency"]
        )

        # ========================================================
        # OPEN SMS COMPOSER
        # ========================================================

        open_safeguard_sms(
            finder,
            test_latitude,
            test_longitude
        )

    else:

        print()
        print("=" * 70)

        print(
            "❌ NO HEALTHCARE FACILITY AVAILABLE"
        )

        print("=" * 70)

        print(
            "SafeGuard will not attempt to open SMS."
        )