import requests
import math
import time


class SafeGuardHospitalFinder:

    def __init__(self):

        print()
        print("=" * 70)
        print("       SAFEGUARD AI - HOSPITAL FINDER")
        print("=" * 70)

        self.hospitals = []
        self.nearest_hospital = None

        # OpenStreetMap Overpass servers
        self.overpass_urls = [
            "https://overpass-api.de/api/interpreter",
            "https://overpass.kumi.systems/api/interpreter"
        ]

        # Identify our application properly
        self.headers = {
            "User-Agent":
                "SafeGuardAI/1.0 EmergencyPrototype"
        }


    # ========================================================
    # DISTANCE CALCULATION
    # ========================================================

    def calculate_distance(
        self,
        latitude1,
        longitude1,
        latitude2,
        longitude2
    ):

        # Earth radius in kilometres
        earth_radius = 6371.0

        lat1 = math.radians(latitude1)
        lat2 = math.radians(latitude2)

        delta_lat = math.radians(
            latitude2 - latitude1
        )

        delta_lon = math.radians(
            longitude2 - longitude1
        )

        a = (
            math.sin(delta_lat / 2) ** 2
            +
            math.cos(lat1)
            *
            math.cos(lat2)
            *
            math.sin(delta_lon / 2) ** 2
        )

        c = 2 * math.atan2(
            math.sqrt(a),
            math.sqrt(1 - a)
        )

        return earth_radius * c


    # ========================================================
    # SEARCH HOSPITALS
    # ========================================================

    def search_hospitals(
        self,
        latitude,
        longitude,
        radius=10000
    ):

        print()
        print("=" * 70)
        print("🏥 SEARCHING FOR REAL NEARBY HOSPITALS")
        print("=" * 70)

        print()
        print(
            f"Latitude  : {latitude:.6f}"
        )

        print(
            f"Longitude : {longitude:.6f}"
        )

        print(
            f"Search radius : {radius / 1000:.1f} km"
        )


        # ----------------------------------------------------
        # Overpass query
        # ----------------------------------------------------
        #
        # Search for hospitals around the real device
        # location.
        #
        # node / way / relation are all included.
        #

        query = f"""
        [out:json][timeout:25];

        (
          nwr["amenity"="hospital"]
          (around:{radius},{latitude},{longitude});

          nwr["healthcare"="hospital"]
          (around:{radius},{latitude},{longitude});
        );

        out center tags;
        """


        response = None


        # ----------------------------------------------------
        # Try available Overpass servers
        # ----------------------------------------------------

        for server in self.overpass_urls:

            try:

                print()
                print(
                    "Connecting to:",
                    server
                )

                response = requests.post(
                    server,
                    data=query,
                    headers=self.headers,
                    timeout=30
                )

                if response.status_code == 200:

                    print(
                        "✓ Hospital data received."
                    )

                    break

                else:

                    print(
                        f"⚠ Server returned HTTP "
                        f"{response.status_code}"
                    )

            except requests.RequestException as error:

                print()
                print(
                    "⚠ Hospital server connection failed."
                )

                print(error)

                response = None


        if response is None:

            print()
            print(
                "❌ Could not connect to hospital data service."
            )

            return []


        # ====================================================
        # PARSE RESULTS
        # ====================================================

        try:

            data = response.json()

        except Exception as error:

            print()
            print(
                "❌ Could not read hospital data."
            )

            print(error)

            return []


        elements = data.get(
            "elements",
            []
        )


        print()
        print(
            f"Raw hospitals found: {len(elements)}"
        )


        hospitals = []


        # ====================================================
        # PROCESS EACH HOSPITAL
        # ====================================================

        for element in elements:

            tags = element.get(
                "tags",
                {}
            )


            name = tags.get(
                "name"
            )


            # Ignore unnamed entries
            if not name:

                name = "Unnamed Hospital"


            # ------------------------------------------------
            # Coordinates
            # ------------------------------------------------

            hospital_latitude = None
            hospital_longitude = None


            if (
                "lat" in element
                and
                "lon" in element
            ):

                hospital_latitude = element["lat"]

                hospital_longitude = element["lon"]


            elif "center" in element:

                center = element["center"]

                hospital_latitude = center.get(
                    "lat"
                )

                hospital_longitude = center.get(
                    "lon"
                )


            if (
                hospital_latitude is None
                or
                hospital_longitude is None
            ):

                continue


            # ------------------------------------------------
            # Distance
            # ------------------------------------------------

            distance = self.calculate_distance(
                latitude,
                longitude,
                hospital_latitude,
                hospital_longitude
            )


            # ------------------------------------------------
            # Address information
            # ------------------------------------------------

            address_parts = []


            for key in [
                "addr:housenumber",
                "addr:street",
                "addr:suburb",
                "addr:city",
                "addr:postcode"
            ]:

                if key in tags:

                    address_parts.append(
                        tags[key]
                    )


            address = ", ".join(
                address_parts
            )


            # ------------------------------------------------
            # Phone
            # ------------------------------------------------

            phone = (
                tags.get("phone")
                or
                tags.get("contact:phone")
                or
                "Not available"
            )


            hospital = {

                "name": name,

                "latitude":
                    float(hospital_latitude),

                "longitude":
                    float(hospital_longitude),

                "distance_km":
                    round(distance, 2),

                "address":
                    address,

                "phone":
                    phone
            }


            hospitals.append(
                hospital
            )


        # ====================================================
        # REMOVE DUPLICATES
        # ====================================================

        unique_hospitals = {}

        for hospital in hospitals:

            key = (
                hospital["name"].lower(),
                round(hospital["latitude"], 5),
                round(hospital["longitude"], 5)
            )

            unique_hospitals[key] = hospital


        hospitals = list(
            unique_hospitals.values()
        )


        # ====================================================
        # SORT BY DISTANCE
        # ====================================================

        hospitals.sort(
            key=lambda hospital:
                hospital["distance_km"]
        )


        self.hospitals = hospitals


        # ====================================================
        # DISPLAY RESULTS
        # ====================================================

        print()
        print("=" * 70)
        print("🏥 NEARBY HOSPITALS")
        print("=" * 70)


        if not hospitals:

            print()
            print(
                "❌ No hospitals found within "
                f"{radius / 1000:.1f} km."
            )

            return []


        for number, hospital in enumerate(
            hospitals[:10],
            start=1
        ):

            print()

            print(
                f"{number}. {hospital['name']}"
            )

            print(
                f"   Distance : "
                f"{hospital['distance_km']:.2f} km"
            )

            if hospital["address"]:

                print(
                    f"   Address  : "
                    f"{hospital['address']}"
                )

            print(
                f"   Phone    : "
                f"{hospital['phone']}"
            )


        # ====================================================
        # SELECT NEAREST
        # ====================================================

        self.nearest_hospital = hospitals[0]


        print()
        print("=" * 70)
        print("🚨 AI HOSPITAL SELECTION")
        print("=" * 70)

        print()
        print(
            "Selected hospital:"
        )

        print(
            self.nearest_hospital["name"]
        )

        print()
        print(
            f"Distance: "
            f"{self.nearest_hospital['distance_km']:.2f} km"
        )

        print()
        print(
            "✓ Nearest hospital selected."
        )

        print("=" * 70)


        return hospitals


    # ========================================================
    # GET SELECTED HOSPITAL
    # ========================================================

    def get_nearest_hospital(self):

        return self.nearest_hospital


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    from location_manager import SafeGuardLocation


    print()
    print(
        "Starting real GPS + hospital test..."
    )


    # --------------------------------------------------------
    # Get real location
    # --------------------------------------------------------

    location_system = SafeGuardLocation()

    location = location_system.get_location()


    if location is None:

        print()
        print(
            "❌ Real location unavailable."
        )

        print(
            "Hospital search cancelled."
        )

        exit()


    latitude = location["latitude"]

    longitude = location["longitude"]


    # --------------------------------------------------------
    # Hospital finder
    # --------------------------------------------------------

    hospital_finder = SafeGuardHospitalFinder()


    hospitals = hospital_finder.search_hospitals(
        latitude,
        longitude,
        radius=10000
    )


    # --------------------------------------------------------
    # Final result
    # --------------------------------------------------------

    nearest = (
        hospital_finder
        .get_nearest_hospital()
    )


    print()
    print("=" * 70)
    print("SAFEGUARD AI - HOSPITAL TEST RESULT")
    print("=" * 70)


    if nearest:

        print()
        print(
            "🏥 SELECTED HOSPITAL:"
        )

        print(
            nearest["name"]
        )

        print()
        print(
            f"Distance: "
            f"{nearest['distance_km']:.2f} km"
        )

        print()
        print(
            f"Latitude: "
            f"{nearest['latitude']:.6f}"
        )

        print(
            f"Longitude: "
            f"{nearest['longitude']:.6f}"
        )

        print()
        print(
            "Hospital selection successful."
        )

    else:

        print()
        print(
            "❌ No hospital selected."
        )


    print()
    print("=" * 70)
    print("Hospital test completed.")
    print("=" * 70)