import subprocess
import json
import os
import time


class SafeGuardLocation:

    def __init__(self):

        print()
        print("=" * 65)
        print("       SAFEGUARD AI - REAL LOCATION SYSTEM")
        print("=" * 65)

        self.latitude = None
        self.longitude = None
        self.accuracy = None
        self.status = "NOT CONNECTED"

        print("Windows Geolocation Service: CHECKING...")

        self.check_windows_location_service()


    # ========================================================
    # CHECK WINDOWS LOCATION SERVICE
    # ========================================================

    def check_windows_location_service(self):

        try:

            result = subprocess.run(
                [
                    "powershell",
                    "-Command",
                    "(Get-Service lfsvc).Status"
                ],
                capture_output=True,
                text=True,
                timeout=5
            )

            status = result.stdout.strip()

            if status == "Running":

                print("✓ Windows Location Service: ONLINE")

            else:

                print(
                    "⚠ Windows Location Service:",
                    status
                )

        except Exception as error:

            print(
                "⚠ Could not check Windows Location Service."
            )

            print(error)


    # ========================================================
    # GET REAL WINDOWS LOCATION
    # ========================================================

    def get_location(self):

        print()
        print("=" * 65)
        print("📍 REQUESTING REAL DEVICE LOCATION")
        print("=" * 65)

        print()
        print("Waiting for Windows to provide location...")
        print("This may take a few seconds.")


        # ----------------------------------------------------
        # PowerShell script
        # ----------------------------------------------------

        powershell_script = r'''
Add-Type -AssemblyName System.Device

$watcher = New-Object System.Device.Location.GeoCoordinateWatcher(
    [System.Device.Location.GeoPositionAccuracy]::Default
)

$watcher.Start()

$timeout = 15
$start = Get-Date

while (
    $watcher.Status -eq "NoData" -or
    $watcher.Status -eq "Initializing"
) {

    Start-Sleep -Milliseconds 500

    if (
        ((Get-Date) - $start).TotalSeconds -ge $timeout
    ) {
        break
    }
}

if (
    $watcher.Position.Location.IsUnknown -eq $false
) {

    $location = $watcher.Position.Location

    [PSCustomObject]@{
        Latitude = $location.Latitude
        Longitude = $location.Longitude
        Accuracy = $location.HorizontalAccuracy
        Status = $watcher.Status.ToString()
    } | ConvertTo-Json -Compress

}
else {

    [PSCustomObject]@{
        Latitude = $null
        Longitude = $null
        Accuracy = $null
        Status = $watcher.Status.ToString()
    } | ConvertTo-Json -Compress
}

$watcher.Stop()
'''


        try:

            result = subprocess.run(
                [
                    "powershell",
                    "-NoProfile",
                    "-ExecutionPolicy",
                    "Bypass",
                    "-Command",
                    powershell_script
                ],
                capture_output=True,
                text=True,
                timeout=25
            )


            if result.returncode != 0:

                print()
                print("❌ Windows location request failed.")

                print(result.stderr)

                return None


            output = result.stdout.strip()


            if not output:

                print()
                print("❌ Windows returned no location.")

                return None


            # ------------------------------------------------
            # Read JSON
            # ------------------------------------------------

            data = json.loads(output)


            latitude = data.get("Latitude")
            longitude = data.get("Longitude")
            accuracy = data.get("Accuracy")
            status = data.get("Status")


            # ------------------------------------------------
            # Validate
            # ------------------------------------------------

            if (
                latitude is None
                or
                longitude is None
            ):

                print()
                print("❌ REAL LOCATION NOT AVAILABLE.")

                print()
                print(
                    "Windows Location Status:",
                    status
                )

                print()
                print(
                    "Make sure Windows Location is enabled."
                )

                return None


            # ------------------------------------------------
            # Store
            # ------------------------------------------------

            self.latitude = float(latitude)

            self.longitude = float(longitude)


            if accuracy is not None:

                self.accuracy = float(
                    accuracy
                )

            else:

                self.accuracy = None


            self.status = "REAL WINDOWS LOCATION"


            # ------------------------------------------------
            # Display
            # ------------------------------------------------

            print()
            print("✅ REAL LOCATION RECEIVED")
            print("=" * 65)

            print(
                f"Latitude  : {self.latitude:.6f}"
            )

            print(
                f"Longitude : {self.longitude:.6f}"
            )


            if self.accuracy is not None:

                print(
                    f"Accuracy  : "
                    f"{self.accuracy:.1f} meters"
                )


            print(
                f"Source    : Windows Geolocation"
            )

            print(
                f"Status    : {status}"
            )

            print("=" * 65)


            return {
                "latitude": self.latitude,
                "longitude": self.longitude,
                "accuracy": self.accuracy,
                "status": self.status
            }


        except subprocess.TimeoutExpired:

            print()
            print(
                "❌ Location request timed out."
            )

            return None


        except json.JSONDecodeError:

            print()
            print(
                "❌ Windows returned invalid location data."
            )

            print()
            print("Raw response:")
            print(result.stdout)

            return None


        except Exception as error:

            print()
            print(
                "❌ Location error:"
            )

            print(error)

            return None


    # ========================================================
    # DISPLAY CURRENT LOCATION
    # ========================================================

    def display_location(self):

        print()

        if (
            self.latitude is None
            or
            self.longitude is None
        ):

            print(
                "📍 Current location unavailable."
            )

            return


        print("=" * 65)
        print("CURRENT REAL DEVICE LOCATION")
        print("=" * 65)

        print(
            f"Latitude  : {self.latitude:.6f}"
        )

        print(
            f"Longitude : {self.longitude:.6f}"
        )

        if self.accuracy is not None:

            print(
                f"Accuracy  : "
                f"{self.accuracy:.1f} meters"
            )

        print(
            f"Source    : {self.status}"
        )

        print("=" * 65)


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    location_system = SafeGuardLocation()

    location = location_system.get_location()

    if location is not None:

        location_system.display_location()

        print()
        print(
            "✓ REAL LOCATION TEST SUCCESSFUL"
        )

    else:

        print()
        print(
            "⚠ REAL LOCATION COULD NOT BE OBTAINED."
        )

        print()
        print(
            "No demo coordinates are being used."
        )

    print()
    print("=" * 65)
    print("Location test completed.")
    print("=" * 65)