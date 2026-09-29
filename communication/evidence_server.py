
import os
import json

from flask import (
    Flask,
    render_template_string,
    send_from_directory,
    abort
)


# ============================================================
# SAFEGUARD AI - DYNAMIC EMERGENCY EVIDENCE SERVER
# ============================================================

app = Flask(__name__)


# ============================================================
# PROJECT PATHS
# ============================================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)


EVIDENCE_DIR = os.path.join(
    PROJECT_ROOT,
    "evidence"
)


OUTBOX_DIR = os.path.join(
    PROJECT_ROOT,
    "communication",
    "outbox"
)


# ============================================================
# FIND LATEST EMERGENCY PACKAGE
# ============================================================

def get_latest_package():

    if not os.path.exists(OUTBOX_DIR):

        return None


    files = []

    for filename in os.listdir(OUTBOX_DIR):

        if (
            filename.startswith(
                "emergency_package_"
            )
            and
            filename.endswith(".json")
        ):

            full_path = os.path.join(
                OUTBOX_DIR,
                filename
            )

            files.append(full_path)


    if not files:

        return None


    files.sort(
        key=os.path.getmtime,
        reverse=True
    )


    latest_file = files[0]


    try:

        with open(
            latest_file,
            "r",
            encoding="utf-8"
        ) as file:

            package = json.load(file)


        return package


    except Exception as error:

        print(
            "Error reading emergency package:",
            error
        )

        return None


# ============================================================
# EMERGENCY WEBPAGE
# ============================================================

HTML = """
<!DOCTYPE html>

<html>

<head>

<meta charset="UTF-8">

<meta name="viewport"
      content="width=device-width, initial-scale=1.0">

<meta http-equiv="refresh" content="10">

<title>SafeGuard AI Emergency</title>


<style>

body {

    background: #050505;

    color: white;

    font-family: Arial, sans-serif;

    margin: 0;

    padding: 20px;

}


.container {

    max-width: 850px;

    margin: auto;

}


.header {

    border: 2px solid #ff3030;

    padding: 20px;

    border-radius: 12px;

    margin-bottom: 20px;

}


.emergency {

    color: #ff3030;

    font-size: 28px;

    font-weight: bold;

}


.section {

    background: #111;

    padding: 20px;

    margin-bottom: 15px;

    border-radius: 10px;

}


.value {

    font-size: 18px;

    margin: 8px 0;

}


.label {

    color: #999;

}


img,
video {

    width: 100%;

    max-height: 500px;

    object-fit: contain;

    background: black;

    border-radius: 8px;

}


a {

    color: #4da6ff;

}


.warning {

    color: #ff3030;

    font-weight: bold;

}


</style>

</head>


<body>


<div class="container">


<div class="header">

<div class="emergency">

🚨 SAFEGUARD AI EMERGENCY

</div>

<p>
AUTONOMOUS ACCIDENT RESPONSE SYSTEM
</p>

</div>


{% if package %}


<!-- ===================================================== -->
<!-- RIDER -->
<!-- ===================================================== -->

<div class="section">

<h2>👤 Rider Information</h2>

<div class="value">
<span class="label">Name:</span>
{{ package.rider.name }}
</div>

<div class="value">
<span class="label">Mobile:</span>
{{ package.rider.phone }}
</div>

<div class="value">
<span class="label">Blood Group:</span>
{{ package.rider.blood_group }}
</div>

<div class="value">
<span class="label">Family Contact:</span>
{{ package.rider.family_contact }}
</div>

</div>


<!-- ===================================================== -->
<!-- INCIDENT -->
<!-- ===================================================== -->

<div class="section">

<h2>🚨 Incident</h2>

<div class="value">
<span class="label">Posture:</span>
{{ package.incident.posture }}
</div>

<div class="value">
<span class="label">Movement:</span>
{{ package.incident.movement }}
</div>

<div class="value">
<span class="label">Rider Status:</span>
{{ package.incident.rider_status }}
</div>

</div>


<!-- ===================================================== -->
<!-- SEVERITY -->
<!-- ===================================================== -->

<div class="section">

<h2>⚠️ Incident Severity</h2>

<div class="value">
Severity:
{{ package.incident.severity_percent }}%
</div>

<div class="value">
Severity Level:
{{ package.incident.severity_level }}
</div>

</div>


<!-- ===================================================== -->
<!-- IMPACT -->
<!-- ===================================================== -->

<div class="section">

<h2>💥 Impact Analysis</h2>

<div class="value">
Speed:
{{ package.incident.speed_kmh }} km/h
</div>

<div class="value">
Peak Acceleration:
{{ package.incident.peak_acceleration_g }} g
</div>

<div class="value">
Impact Duration:
{{ package.incident.impact_duration_sec }} sec
</div>

<div class="value">
Impact Force:
{{ package.incident.impact_force_kn }} kN
</div>

<div class="value">
Vehicle Tilt:
{{ package.incident.vehicle_tilt_deg }}°
</div>

</div>


<!-- ===================================================== -->
<!-- LOCATION -->
<!-- ===================================================== -->

<div class="section">

<h2>📍 Current GPS Location</h2>

<div class="value">

Latitude:
{{ package.location.latitude }}

</div>

<div class="value">

Longitude:
{{ package.location.longitude }}

</div>


<p>

<a
href="https://www.google.com/maps/search/?api=1&query={{ package.location.latitude }},{{ package.location.longitude }}"
target="_blank"
>

🗺️ Open Location in Google Maps

</a>

</p>

</div>


<!-- ===================================================== -->
<!-- HOSPITAL -->
<!-- ===================================================== -->

<div class="section">

<h2>🏥 Selected Hospital</h2>

<div class="value">

{{ package.destination.hospital_name }}

</div>

<div class="value">

Distance:
{{ package.destination.distance_km }} km

</div>

<div class="value">

Hospital Contact:
{{ package.destination.hospital_phone }}

</div>

</div>


<!-- ===================================================== -->
<!-- PHOTO -->
<!-- ===================================================== -->

<div class="section">

<h2>📸 Accident Photo</h2>


{% if photo_exists %}

<img
src="/evidence/{{ photo_filename }}"
alt="Accident Photo"
>


{% else %}

<p class="warning">
⚠ Accident photo unavailable.
</p>

{% endif %}


</div>


<!-- ===================================================== -->
<!-- VIDEO -->
<!-- ===================================================== -->

<div class="section">

<h2>🎥 Accident Video</h2>


{% if video_exists %}

<video controls>

<source
src="/evidence/{{ video_filename }}"
type="video/mp4"
>

Your browser does not support video playback.

</video>


{% else %}

<p class="warning">
⚠ Accident video unavailable.
</p>

{% endif %}


</div>


<!-- ===================================================== -->
<!-- SYSTEM STATUS -->
<!-- ===================================================== -->

<div class="section">

<h2>📡 SafeGuard Communication Status</h2>

<div class="value">
Status:
{{ package.status }}
</div>

<div class="value">
Package Created:
{{ package.created_at }}
</div>

</div>


{% else %}


<div class="section">

<h2>ℹ️ No Emergency Package</h2>

<p>
No SafeGuard emergency package is currently available.
</p>

</div>


{% endif %}


</div>

</body>

</html>
"""


# ============================================================
# MAIN PAGE
# ============================================================

@app.route("/")
def emergency_page():

    package = get_latest_package()


    photo_exists = False
    video_exists = False

    photo_filename = ""
    video_filename = ""


    if package:

        photo_path = package.get(
            "evidence",
            {}
        ).get(
            "photo"
        )


        video_path = package.get(
            "evidence",
            {}
        ).get(
            "video"
        )


        # ----------------------------------------------------
        # PHOTO
        # ----------------------------------------------------

        if photo_path:

            photo_filename = os.path.basename(
                photo_path
            )


            photo_full_path = os.path.join(
                EVIDENCE_DIR,
                photo_filename
            )


            photo_exists = os.path.isfile(
                photo_full_path
            )


        # ----------------------------------------------------
        # VIDEO
        # ----------------------------------------------------

        if video_path:

            video_filename = os.path.basename(
                video_path
            )


            video_full_path = os.path.join(
                EVIDENCE_DIR,
                video_filename
            )


            video_exists = os.path.isfile(
                video_full_path
            )


    return render_template_string(

        HTML,

        package=package,

        photo_exists=photo_exists,

        video_exists=video_exists,

        photo_filename=photo_filename,

        video_filename=video_filename

    )


# ============================================================
# SERVE EVIDENCE
# ============================================================

@app.route(
    "/evidence/<path:filename>"
)
def evidence(filename):

    # Prevent access outside evidence directory

    safe_path = os.path.abspath(
        os.path.join(
            EVIDENCE_DIR,
            filename
        )
    )


    evidence_root = os.path.abspath(
        EVIDENCE_DIR
    )


    if not safe_path.startswith(
        evidence_root + os.sep
    ):

        abort(403)


    if not os.path.isfile(
        safe_path
    ):

        abort(404)


    return send_from_directory(
        EVIDENCE_DIR,
        filename
    )


# ============================================================
# START SERVER
# ============================================================

if __name__ == "__main__":

    print()

    print("=" * 70)

    print(
        "       SAFEGUARD AI - DYNAMIC EVIDENCE SERVER"
    )

    print("=" * 70)


    print()

    print(
        "Evidence directory:"
    )

    print(
        EVIDENCE_DIR
    )


    print()

    print(
        "Emergency package directory:"
    )

    print(
        OUTBOX_DIR
    )


    print()

    print(
        "Loading latest emergency package..."
    )


    package = get_latest_package()


    if package:

        print(
            "✓ Emergency package loaded"
        )

        print()

        print(
            "Hospital:",
            package.get(
                "destination",
                {}
            ).get(
                "hospital_name",
                "Unknown"
            )
        )

    else:

        print(
            "⚠ No emergency package found"
        )


    print()

    print(
        "Starting server..."
    )


    print()

    print(
        "Open on this computer:"
    )

    print(
        "http://127.0.0.1:5000"
    )


    print()

    print(
        "Open from another device on the same network:"
    )

    print(
        "http://192.168.1.6:5000"
    )


    print()

    print("=" * 70)


    app.run(
        host="0.0.0.0",
        port=5000,
        debug=False
    )