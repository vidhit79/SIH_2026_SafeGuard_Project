# ============================================================
# SAFEGUARD AI
# hospital_finder.py
#
# AUTOMATIC HEALTHCARE FACILITY FINDER
#
# Features:
#   - ONE automatic 60 KM search
#   - No 5 KM / 10 KM / 15 KM / 30 KM searches
#   - Hospitals
#   - Clinics
#   - Doctors / Medical Centres
#   - Healthcare Centres
#   - Calculates actual geographic distance
#   - Sorts all returned facilities by distance
#   - Selects nearest healthcare facility
#   - Multiple Overpass servers
#   - Fast timeout / automatic fallback
#
# ============================================================

import math
import time
import requests


class SafeGuardHospitalFinder:

    """
    SafeGuard AI Healthcare Facility Finder

    Searches ONE complete geographic radius:

        60 KM

    The search includes:

        Hospitals
        Clinics
        Doctors / Medical Centres
        Healthcare Centres

    Every returned facility is analyzed.

    The nearest returned healthcare facility is selected
    using Haversine geographic distance.

    IMPORTANT:

    60 KM is a geographic radius, NOT road-driving distance.

    """

    # ========================================================
    # CONFIGURATION
    # ========================================================

    MAX_SEARCH_RADIUS_KM = 60

    MAX_SEARCH_RADIUS_METERS = (
        MAX_SEARCH_RADIUS_KM * 1000
    )

    # Short timeout so the emergency system does not hang
    # for a long time on a failed public server.
    REQUEST_TIMEOUT = 15

    # Maximum number of retries per server
    MAX_RETRIES_PER_SERVER = 1

    # Public Overpass instances.
    #
    # Public Overpass servers can occasionally be overloaded.
    # The program automatically moves to the next server.
    #
    OVERPASS_SERVERS = [

        "https://overpass-api.de/api/interpreter",

        "https://overpass.private.coffee/api/interpreter",

        "https://overpass.nchc.org.tw/api/interpreter",

        "https://overpass.osm.jp/api/interpreter",
    ]

    USER_AGENT = (
        "SafeGuard-AI-Emergency-System/1.0 "
        "(OpenStreetMap healthcare facility search)"
    )

    # ========================================================
    # INITIALIZATION
    # ========================================================

    def __init__(self):

        self.hospitals = []

        self.all_facilities = []

        self.nearest_hospital = None

        self.search_completed = False

        self.search_successful = False

        self.last_search_radius = (
            self.MAX_SEARCH_RADIUS_METERS
        )

        self.last_error = None

        self.search_time_seconds = 0.0

    # ========================================================
    # DISTANCE
    # ========================================================

    @staticmethod
    def calculate_distance(
        lat1,
        lon1,
        lat2,
        lon2
    ):

        """
        Calculate Haversine geographic distance.

        Returns:
            kilometres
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
            *
            math.cos(lat2)
            *
            math.sin(dlon / 2) ** 2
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
    # BUILD QUERY
    # ========================================================

    def build_query(
        self,
        latitude,
        longitude
    ):

        """
        Build ONE complete 60 KM Overpass query.

        No progressive radius search is used.
        """

        radius = self.MAX_SEARCH_RADIUS_METERS

        query = f"""
[out:json][timeout:60];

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

    nwr(
        around:{radius},
        {latitude},
        {longitude}
    )["healthcare"="medical_center"];
);

out center tags;
"""

        return query

    # ========================================================
    # GET COORDINATES
    # ========================================================

    @staticmethod
    def get_element_coordinates(
        element
    ):

        """
        OSM node:
            lat / lon

        OSM way/relation:
            center.lat / center.lon
        """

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

        center = element.get(
            "center"
        )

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
    # FACILITY TYPE
    # ========================================================

    @staticmethod
    def determine_facility_type(
        tags
    ):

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
        # DOCTOR
        # ----------------------------------------------------

        if (
            amenity == "doctors"
            or
            healthcare == "doctor"
        ):

            return "DOCTOR / MEDICAL CENTRE"

        # ----------------------------------------------------
        # HEALTHCARE CENTRE
        # ----------------------------------------------------

        if healthcare in (
            "centre",
            "center"
        ):

            return "HEALTHCARE CENTRE"

        # ----------------------------------------------------
        # MEDICAL CENTRE
        # ----------------------------------------------------

        if healthcare in (
            "medical_centre",
            "medical_center"
        ):

            return "MEDICAL CENTRE"

        return "HEALTHCARE FACILITY"

    # ========================================================
    # NORMALIZE FACILITY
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

        coordinates = (
            self.get_element_coordinates(
                element
            )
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
            tags.get("brand")
            or
            "Unnamed Healthcare Facility"
        )

        # ----------------------------------------------------
        # DISTANCE
        # ----------------------------------------------------

        distance_km = (
            self.calculate_distance(
                accident_latitude,
                accident_longitude,
                latitude,
                longitude
            )
        )

        # ----------------------------------------------------
        # PHONE
        # ----------------------------------------------------

        phone = (
            tags.get("phone")
            or
            tags.get("contact:phone")
            or
            tags.get("contact_phone")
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

            "addr:neighbourhood",

            "addr:suburb",

            "addr:village",

            "addr:town",

            "addr:city",

            "addr:district",

            "addr:county",

            "addr:state",

            "addr:postcode",

        ]

        for key in address_keys:

            value = tags.get(
                key
            )

            if value:

                address_parts.append(
                    str(value)
                )

        address = ", ".join(
            address_parts
        )

        if not address:

            address = (
                tags.get(
                    "addr:full"
                )
                or
                "Address not available"
            )

        # ----------------------------------------------------
        # TYPE
        # ----------------------------------------------------

        facility_type = (
            self.determine_facility_type(
                tags
            )
        )

        # ----------------------------------------------------
        # EMERGENCY
        # ----------------------------------------------------

        emergency = (
            tags.get(
                "emergency",
                "unknown"
            )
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

        opening_hours = (
            tags.get(
                "opening_hours"
            )
            or
            "Not available"
        )

        # ----------------------------------------------------
        # RETURN FACILITY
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

            "tags": tags,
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
                facility.get(
                    "osm_type"
                ),
                facility.get(
                    "osm_id"
                )
            )

            if key not in unique:

                unique[key] = facility

        return list(
            unique.values()
        )

    # ========================================================
    # SEARCH OVERPASS
    # ========================================================

    def search_overpass(
        self,
        latitude,
        longitude
    ):

        """
        Automatically tries available Overpass servers.

        The first successful response is used.

        This prevents the emergency system from waiting
        indefinitely for one overloaded server.
        """

        query = self.build_query(
            latitude,
            longitude
        )

        headers = {

            "User-Agent":
                self.USER_AGENT,

            "Accept":
                "application/json",

        }

        total_servers = len(
            self.OVERPASS_SERVERS
        )

        for index, server in enumerate(
            self.OVERPASS_SERVERS,
            start=1
        ):

            print()
            print(
                f"Trying healthcare search server "
                f"{index}/{total_servers}..."
            )

            print(
                server
            )

            try:

                start_time = time.time()

                response = requests.post(

                    server,

                    data={
                        "data": query
                    },

                    headers=headers,

                    timeout=(
                        self.REQUEST_TIMEOUT
                    )
                )

                elapsed = (
                    time.time()
                    -
                    start_time
                )

                response.raise_for_status()

                data = response.json()

                elements = data.get(
                    "elements",
                    []
                )

                print()

                print(
                    "✓ HEALTHCARE SEARCH SUCCESSFUL"
                )

                print(
                    f"Server response time: "
                    f"{elapsed:.2f} seconds"
                )

                print(
                    f"OSM objects received: "
                    f"{len(elements)}"
                )

                return elements

            except Exception as error:

                self.last_error = error

                print()

                print(
                    "⚠ Server unavailable."
                )

                print(
                    f"Reason: {error}"
                )

                print(
                    "Automatically trying next server..."
                )

                continue

        print()
        print(
            "❌ ALL HEALTHCARE SEARCH SERVERS FAILED."
        )

        return []

    # ========================================================
    # MAIN SEARCH
    # ========================================================

    def search_hospitals(
        self,
        latitude,
        longitude,
        radius=None
    ):

        """
        Main search function.

        IMPORTANT:

        Any radius passed by old dashboard code is ignored.

        SafeGuard always performs ONE complete 60 KM search.
        """

        search_start = time.time()

        # ----------------------------------------------------
        # RESET
        # ----------------------------------------------------

        self.hospitals = []

        self.all_facilities = []

        self.nearest_hospital = None

        self.search_completed = False

        self.search_successful = False

        # ----------------------------------------------------
        # VALIDATE COORDINATES
        # ----------------------------------------------------

        try:

            latitude = float(
                latitude
            )

            longitude = float(
                longitude
            )

        except (
            TypeError,
            ValueError
        ):

            print(
                "❌ Invalid accident coordinates."
            )

            self.search_completed = True

            return []

        if not (
            -90 <= latitude <= 90
        ):

            print(
                "❌ Invalid latitude."
            )

            self.search_completed = True

            return []

        if not (
            -180 <= longitude <= 180
        ):

            print(
                "❌ Invalid longitude."
            )

            self.search_completed = True

            return []

        # ====================================================
        # HEADER
        # ====================================================

        print()
        print(
            "=" * 70
        )

        print(
            "SAFEGUARD AI - AUTOMATIC HEALTHCARE FINDER"
        )

        print(
            "=" * 70
        )

        print(
            f"Accident latitude : {latitude}"
        )

        print(
            f"Accident longitude: {longitude}"
        )

        print()
        print(
            "SEARCH CONFIGURATION"
        )

        print(
            "--------------------"
        )

        print(
            "Maximum search radius: 60 KM"
        )

        print(
            "Search mode: ONE COMPLETE 60 KM SEARCH"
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

        print(
            "✓ Other mapped healthcare facilities"
        )

        print()
        print(
            "No progressive radius search."
        )

        print(
            "No 5 KM search."
        )

        print(
            "No 10 KM search."
        )

        print(
            "No 15 KM search."
        )

        print(
            "No 30 KM search."
        )

        print(
            "No 50 KM search."
        )

        print()
        print(
            "SafeGuard will search the complete 60 KM"
        )

        print(
            "geographic radius and analyze returned"
        )

        print(
            "healthcare facilities by distance."
        )

        # ====================================================
        # SEARCH
        # ====================================================

        print()
        print(
            "=" * 70
        )

        print(
            "SEARCHING HEALTHCARE FACILITIES"
        )

        print(
            "=" * 70
        )

        print(
            "Search radius: 60 KM"
        )

        print()
        print(
            "Starting automatic search..."
        )

        elements = (
            self.search_overpass(
                latitude,
                longitude
            )
        )

        # ====================================================
        # NO RESULTS
        # ====================================================

        if not elements:

            self.search_completed = True

            self.search_successful = False

            self.search_time_seconds = (
                time.time()
                -
                search_start
            )

            print()
            print(
                "=" * 70
            )

            print(
                "❌ NO HEALTHCARE FACILITIES FOUND"
            )

            print(
                "within the mapped 60 KM OSM search area."
            )

            print(
                f"Search time: "
                f"{self.search_time_seconds:.2f} seconds"
            )

            print(
                "=" * 70
            )

            return []

        # ====================================================
        # NORMALIZE
        # ====================================================

        facilities = []

        for element in elements:

            facility = (
                self.normalize_facility(
                    element,
                    latitude,
                    longitude
                )
            )

            if facility:

                # Safety check:
                # only accept facilities actually
                # inside the 60 KM geographic radius.

                if (
                    facility["distance_km"]
                    <=
                    self.MAX_SEARCH_RADIUS_KM
                ):

                    facilities.append(
                        facility
                    )

        # ====================================================
        # REMOVE DUPLICATES
        # ====================================================

        facilities = (
            self.remove_duplicates(
                facilities
            )
        )

        # ====================================================
        # SORT BY DISTANCE
        # ====================================================

        facilities.sort(

            key=lambda facility:
                facility[
                    "distance_km"
                ]

        )

        self.all_facilities = facilities

        # ====================================================
        # HOSPITAL LIST
        # ====================================================

        self.hospitals = [

            facility

            for facility
            in facilities

            if facility[
                "type"
            ] == "HOSPITAL"

        ]

        # ====================================================
        # SELECT NEAREST ANY FACILITY
        # ====================================================

        if facilities:

            self.nearest_hospital = (
                facilities[0]
            )

        # ====================================================
        # SUCCESS
        # ====================================================

        self.search_successful = True

        self.search_completed = True

        self.search_time_seconds = (
            time.time()
            -
            search_start
        )

        # ====================================================
        # RESULT
        # ====================================================

        print()
        print(
            "=" * 70
        )

        print(
            "HEALTHCARE SEARCH COMPLETE"
        )

        print(
            "=" * 70
        )

        print(
            f"Unique facilities analyzed: "
            f"{len(facilities)}"
        )

        print(
            f"Hospitals found: "
            f"{len(self.hospitals)}"
        )

        print(
            f"Search time: "
            f"{self.search_time_seconds:.2f} seconds"
        )

        # ====================================================
        # NEAREST
        # ====================================================

        if self.nearest_hospital:

            nearest = (
                self.nearest_hospital
            )

            print()
            print(
                "🚨 NEAREST HEALTHCARE FACILITY"
            )

            print(
                "--------------------------------"
            )

            print(
                f"Name      : "
                f"{nearest['name']}"
            )

            print(
                f"Type      : "
                f"{nearest['type']}"
            )

            print(
                f"Distance  : "
                f"{nearest['distance_km']:.2f} km"
            )

            print(
                f"Phone     : "
                f"{nearest['phone']}"
            )

            print(
                f"Address   : "
                f"{nearest['address']}"
            )

            print(
                f"Latitude  : "
                f"{nearest['latitude']}"
            )

            print(
                f"Longitude : "
                f"{nearest['longitude']}"
            )

        # ====================================================
        # TOP FACILITIES
        # ====================================================

        print()
        print(
            "TOP NEAREST HEALTHCARE FACILITIES"
        )

        print(
            "----------------------------------"
        )

        for index, facility in enumerate(
            facilities[:10],
            start=1
        ):

            print(

                f"{index:02d}. "
                f"{facility['name']} | "
                f"{facility['type']} | "
                f"{facility['distance_km']:.2f} km"

            )

        print()
        print(
            "=" * 70
        )

        return facilities

    # ========================================================
    # GET NEAREST
    # ========================================================

    def get_nearest_hospital(
        self
    ):

        """
        Returns the nearest healthcare facility.

        Despite the historical method name
        get_nearest_hospital(), this may return:

            Hospital
            Clinic
            Doctor / Medical Centre
            Healthcare Centre
        """

        return self.nearest_hospital

    # ========================================================
    # GET ALL FACILITIES
    # ========================================================

    def get_all_facilities(
        self
    ):

        return self.all_facilities

    # ========================================================
    # GET SEARCH STATUS
    # ========================================================

    def get_status(
        self
    ):

        return {

            "completed":
                self.search_completed,

            "successful":
                self.search_successful,

            "facility_count":
                len(
                    self.all_facilities
                ),

            "hospital_count":
                len(
                    self.hospitals
                ),

            "search_radius_km":
                self.MAX_SEARCH_RADIUS_KM,

            "search_time_seconds":
                self.search_time_seconds,

            "nearest_facility":
                self.nearest_hospital,

        }


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print()
    print(
        "=" * 70
    )

    print(
        "SAFEGUARD AI - HEALTHCARE FINDER TEST"
    )

    print(
        "=" * 70
    )

    try:

        latitude = float(
            input(
                "Enter accident latitude: "
            )
        )

        longitude = float(
            input(
                "Enter accident longitude: "
            )
        )

    except ValueError:

        print(
            "Invalid coordinates."
        )

        raise SystemExit(1)

    finder = (
        SafeGuardHospitalFinder()
    )

    facilities = (
        finder.search_hospitals(
            latitude,
            longitude
        )
    )

    print()
    print(
        "=" * 70
    )

    if facilities:

        nearest = (
            finder.get_nearest_hospital()
        )

        print(
            "FINAL SELECTED FACILITY"
        )

        print(
            "=" * 70
        )

        print(
            f"Name: "
            f"{nearest['name']}"
        )

        print(
            f"Type: "
            f"{nearest['type']}"
        )

        print(
            f"Distance: "
            f"{nearest['distance_km']:.2f} KM"
        )

        print(
            f"Phone: "
            f"{nearest['phone']}"
        )

        print(
            f"Address: "
            f"{nearest['address']}"
        )

        print(
            f"Website: "
            f"{nearest['website']}"
        )

        print(
            f"Latitude: "
            f"{nearest['latitude']}"
        )

        print(
            f"Longitude: "
            f"{nearest['longitude']}"
        )

    else:

        print(
            "NO HEALTHCARE FACILITY FOUND"
        )

    print(
        "=" * 70
    )