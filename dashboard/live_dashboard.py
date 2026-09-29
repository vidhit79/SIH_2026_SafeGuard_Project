import os
import sys
import time
import math
import random
import threading
from datetime import datetime
from collections import deque

import tkinter as tk
import cv2
from PIL import Image, ImageTk
from ultralytics import YOLO

# ============================================================
# SAFEGUARD AI - FINAL LIVE DASHBOARD
# YOLO POSE + SUSPICION + VOICE + PHOTO + VIDEO + GPS
# + NEAREST HOSPITAL + COMMUNICATION + SMS BRIDGE
# ============================================================

# ------------------------------------------------------------
# PROJECT ROOT - IMPORTANT FOR RUNNING dashboard/live_dashboard.py
# ------------------------------------------------------------
THIS_FILE = os.path.abspath(__file__)
DASHBOARD_DIR = os.path.dirname(THIS_FILE)
PROJECT_ROOT = os.path.abspath(os.path.join(DASHBOARD_DIR, os.pardir))

if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# Make project folders reliable Python packages when present.
# __init__.py files are not required on modern Python, but adding
# the project root to sys.path is the key fix for direct execution.

# ------------------------------------------------------------
# SAFEGUARD MODULES
# ------------------------------------------------------------
try:
    from voice.voice_module import SafeGuardVoice
    from location.location_manager import SafeGuardLocation
    from location.hospital_finder import SafeGuardHospitalFinder
    from communication.emergency_communication import SafeGuardEmergencyCommunication
    from communication.evidence_link_generator import SafeGuardEvidenceLinkGenerator
    from safeguard_sms import send_safeguard_emergency
except ModuleNotFoundError as error:
    print("\nSAFEGUARD MODULE IMPORT ERROR")
    print(error)
    print(f"PROJECT_ROOT = {PROJECT_ROOT}")
    print("Expected folders:")
    print(f"  {os.path.join(PROJECT_ROOT, 'voice')}")
    print(f"  {os.path.join(PROJECT_ROOT, 'location')}")
    print(f"  {os.path.join(PROJECT_ROOT, 'communication')}")
    raise

# ------------------------------------------------------------
# SETTINGS
# ------------------------------------------------------------
MODEL_PATH = os.path.join(PROJECT_ROOT, "yolo11n-pose.pt")
CONFIDENCE = 0.50
MOVING_THRESHOLD = 8.0
LOW_MOVEMENT_THRESHOLD = 2.5
MOVEMENT_HISTORY_SIZE = 8
SUSPICION_TIME = 0.5
VIDEO_RECORD_SECONDS = 10.0
VOICE_COOLDOWN = 15.0
DASHBOARD_INTERVAL = 100
MIN_VALID_KEYPOINTS = 5

FAMILY_CONTACT = "+917757875121"
RIDER_NAME = "Test Rider"
RIDER_PHONE = "9876543210"
BLOOD_GROUP = "O+"

EVIDENCE_DIR = os.path.join(PROJECT_ROOT, "evidence")
os.makedirs(EVIDENCE_DIR, exist_ok=True)

# ------------------------------------------------------------
# COLORS
# ------------------------------------------------------------
BLACK = "#000000"
PANEL = "#080808"
CAMERA_BG = "#020202"
WHITE = "#FFFFFF"
GREY = "#888888"
GREEN = "#00FF66"
YELLOW = "#FFD400"
RED = "#FF3030"

# ------------------------------------------------------------
# WINDOW
# ------------------------------------------------------------
root = tk.Tk()
root.title("SafeGuard AI - Emergency Command Center")
root.configure(bg=BLACK)
root.attributes("-fullscreen", True)

# ------------------------------------------------------------
# STATE
# ------------------------------------------------------------
previous_points = None
movement_history = deque(maxlen=MOVEMENT_HISTORY_SIZE)
suspicion_start = None
last_voice_time = 0.0
voice_active = False
emergency_locked = False
system_state = "MONITORING"
emergency_result = ""
current_frame = None

video_writer = None
recording_active = False
recording_start = None
photo_path = ""
video_path = ""
report_path = ""

# Worker state. These are read/written by lightweight background threads.
gps_thread_running = False
gps_completed = False
hospital_thread_running = False
hospital_search_completed = False
communication_thread_running = False
communication_started = False
sms_started = False

previous_time = time.time()
current_fps = 0.0

emergency_data = {}


def reset_emergency_data():
    emergency_data.clear()
    emergency_data.update({
        "rider_name": RIDER_NAME,
        "rider_phone": RIDER_PHONE,
        "blood_group": BLOOD_GROUP,
        "timestamp": "",
        "posture": "",
        "movement": "",
        "confidence": 0.0,
        "vehicle_speed": None,
        "peak_acceleration": None,
        "impact_duration": None,
        "vehicle_tilt": None,
        "impact_force": None,
        "severity_score": 0,
        "severity_level": "",
        "latitude": None,
        "longitude": None,
        "hospital_name": "",
        "hospital_phone": "",
        "hospital_distance": None,
        "photo_path": "",
        "video_path": "",
        "report_path": "",
        "photo_url": "",
        "video_url": "",
        "communication_status": "",
        "sms_status": "",
        "sms_message": "",
        "sms_recipient": "",
        "communication_result": {},
    })


reset_emergency_data()

# ------------------------------------------------------------
# STARTUP
# ------------------------------------------------------------
print("=" * 70)
print(" SAFEGUARD AI - EMERGENCY COMMAND CENTER")
print("=" * 70)
print(f"Project root: {PROJECT_ROOT}")
print(f"Model path:   {MODEL_PATH}")

# ------------------------------------------------------------
# YOLO
# ------------------------------------------------------------
print("Loading YOLO Pose model...")
try:
    model = YOLO(MODEL_PATH)
except Exception as error:
    print("YOLO MODEL ERROR:")
    print(error)
    root.destroy()
    raise
print("YOLO Pose: ONLINE")

# ------------------------------------------------------------
# CLOUDINARY / EVIDENCE
# ------------------------------------------------------------
try:
    evidence_generator = SafeGuardEvidenceLinkGenerator()
    print("Evidence link generator: ONLINE")
except Exception as error:
    print("EVIDENCE LINK GENERATOR ERROR:")
    print(error)
    root.destroy()
    raise

# ------------------------------------------------------------
# CAMERA
# ------------------------------------------------------------
# ------------------------------------------------------------
# CAMERA SELECTION
# ------------------------------------------------------------
print()
print("=" * 70)
print(" SAFEGUARD AI - CAMERA SELECTION")
print("=" * 70)
print("  1. Laptop Camera")
print("  2. Mobile Camera (POCO M7 Pro 5G)")
print("=" * 70)

while True:
    camera_choice = input("Select camera (1/2): ").strip()

    if camera_choice == "1":
        print("Starting Laptop Camera...")
        camera = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        camera_name = "Laptop Camera"
        break

    elif camera_choice == "2":
        print("Starting Mobile Camera...")
        camera = cv2.VideoCapture(2, cv2.CAP_MSMF)
        camera_name = "POCO M7 Pro 5G"

        break

    else:
        print("Invalid choice. Please enter 1 or 2.")
if not camera.isOpened():
    print(f"ERROR: {camera_name} could not be opened.")
    camera.release()
    raise SystemExit(1)

camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

print(f"Camera: ONLINE - {camera_name}")

# ------------------------------------------------------------
# VOICE
# ------------------------------------------------------------
print("Initializing voice system...")
try:
    voice = SafeGuardVoice()
    print("Voice system: ONLINE")
except Exception as error:
    print("VOICE SYSTEM ERROR:")
    print(error)
    camera.release()
    root.destroy()
    raise SystemExit(1)

# ------------------------------------------------------------
# HELPERS
# ------------------------------------------------------------
def distance(p1, p2):
    return math.hypot(p1[0] - p2[0], p1[1] - p2[1])


def midpoint(p1, p2):
    return ((p1[0] + p2[0]) / 2.0, (p1[1] + p2[1]) / 2.0)


def safe_point(person, index):
    try:
        x = float(person[index][0])
        y = float(person[index][1])
        if not math.isfinite(x) or not math.isfinite(y):
            return None
        if x <= 0 or y <= 0:
            return None
        return (x, y)
    except Exception:
        return None


def calculate_posture(person):
    try:
        left_shoulder = safe_point(person, 5)
        right_shoulder = safe_point(person, 6)
        left_hip = safe_point(person, 11)
        right_hip = safe_point(person, 12)
        left_knee = safe_point(person, 13)
        right_knee = safe_point(person, 14)
        left_ankle = safe_point(person, 15)
        right_ankle = safe_point(person, 16)

        required = [left_shoulder, right_shoulder, left_hip, right_hip]
        if any(point is None for point in required):
            return "UNKNOWN"

        shoulder = midpoint(left_shoulder, right_shoulder)
        hip = midpoint(left_hip, right_hip)
        torso_dx = abs(hip[0] - shoulder[0])
        torso_dy = abs(hip[1] - shoulder[1])
        torso_length = math.hypot(torso_dx, torso_dy)
        if torso_length < 10:
            return "UNKNOWN"

        torso_angle = math.degrees(math.atan2(torso_dx, torso_dy))
        points = [left_shoulder, right_shoulder, left_hip, right_hip,
                  left_knee, right_knee, left_ankle, right_ankle]
        valid = [point for point in points if point is not None]
        if len(valid) < MIN_VALID_KEYPOINTS:
            return "UNKNOWN"

        min_x = min(point[0] for point in valid)
        max_x = max(point[0] for point in valid)
        min_y = min(point[1] for point in valid)
        max_y = max(point[1] for point in valid)
        width = max_x - min_x
        height = max_y - min_y
        if height < 10:
            return "UNKNOWN"

        aspect_ratio = width / height
        leg_length = 0.0
        if left_ankle is not None and right_ankle is not None:
            ankle = midpoint(left_ankle, right_ankle)
            leg_length = distance(hip, ankle)

        torso_height = distance(shoulder, hip)

        if torso_angle > 60 and aspect_ratio > 1.15:
            return "LYING"
        if torso_angle < 25 and height > width * 1.25 and leg_length > torso_height * 1.1:
            return "STANDING"
        if torso_angle < 50 and leg_length < torso_height * 1.6:
            return "SITTING"
        if torso_angle > 60:
            return "LYING"
        if height > width * 1.2:
            return "STANDING"
        return "SITTING"
    except Exception:
        return "UNKNOWN"


def select_best_person(result):
    if result.keypoints is None or len(result.keypoints.xy) == 0:
        return None, 0.0
    if result.boxes is None:
        return None, 0.0

    candidates = []
    for index, box in enumerate(result.boxes):
        try:
            class_id = int(box.cls[0])
            confidence = float(box.conf[0])
            if class_id != 0:
                continue
            if index >= len(result.keypoints.xy):
                continue
            candidates.append((index, confidence))
        except Exception:
            continue

    if not candidates:
        return None, 0.0

    best_index, best_confidence = max(candidates, key=lambda item: item[1])
    return result.keypoints.xy[best_index], best_confidence


def calculate_movement(person, previous):
    if person is None or previous is None:
        return 0.0

    indexes = [0, 5, 6, 11, 12, 13, 14, 15, 16]
    movements = []
    for index in indexes:
        current_point = safe_point(person, index)
        previous_point = safe_point(previous, index)
        if current_point is None or previous_point is None:
            continue
        point_distance = distance(current_point, previous_point)
        if point_distance < 100:
            movements.append(point_distance)

    return sum(movements) / len(movements) if movements else 0.0


def save_accident_photo(frame):
    global photo_path
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    photo_path = os.path.join(EVIDENCE_DIR, f"accident_{timestamp}.jpg")
    if not cv2.imwrite(photo_path, frame):
        print("ERROR: Photo could not be saved.")
        photo_path = ""
        return ""
    print("PHOTO SAVED:", photo_path)
    return photo_path


def start_video_recording(frame):
    global video_writer, recording_active, recording_start, video_path
    if recording_active:
        return True

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    video_path = os.path.join(EVIDENCE_DIR, f"accident_{timestamp}.mp4")
    height, width = frame.shape[:2]
    fourcc = cv2.VideoWriter_fourcc(*"mp4v")
    video_writer = cv2.VideoWriter(video_path, fourcc, 20.0, (width, height))

    if not video_writer.isOpened():
        print("ERROR: Could not start video recording.")
        video_writer.release()
        video_writer = None
        video_path = ""
        recording_active = False
        recording_start = None
        return False

    recording_active = True
    recording_start = time.time()
    print("VIDEO RECORDING STARTED:", video_path)
    return True


def stop_video_recording():
    global video_writer, recording_active, recording_start, video_path
    if video_writer is not None:
        try:
            video_writer.release()
        except Exception:
            pass
        video_writer = None

    recording_active = False
    recording_start = None
    if video_path:
        emergency_data["video_path"] = video_path
        print("VIDEO RECORDING SAVED:", video_path)
    return video_path


def update_video_recording(frame):
    if not recording_active:
        return
    if video_writer is not None:
        try:
            video_writer.write(frame)
        except Exception as error:
            print("VIDEO WRITE ERROR:", error)
            stop_video_recording()
            return

    if recording_start is not None and time.time() - recording_start >= VIDEO_RECORD_SECONDS:
        stop_video_recording()


def get_sensor_data():
    # Prototype/demo values. Replace these with real IMU/vehicle sensor data
    # when the hardware module is connected.
    return {
        "vehicle_speed": round(random.uniform(45.0, 75.0), 1),
        "peak_acceleration": round(random.uniform(8.0, 13.0), 2),
        "impact_duration": round(random.uniform(0.10, 0.25), 2),
        "vehicle_tilt": round(random.uniform(55.0, 85.0), 1),
        "impact_force": round(random.uniform(6.0, 12.0), 2),
    }


def calculate_severity(sensor_data, movement):
    peak_acceleration = sensor_data["peak_acceleration"]
    vehicle_tilt = sensor_data["vehicle_tilt"]
    severity_score = 0

    if peak_acceleration >= 12:
        severity_score += 40
    elif peak_acceleration >= 10:
        severity_score += 35
    elif peak_acceleration >= 8:
        severity_score += 25
    else:
        severity_score += 10

    if vehicle_tilt >= 70:
        severity_score += 25
    elif vehicle_tilt >= 50:
        severity_score += 15
    else:
        severity_score += 5

    if movement == "NO MOVEMENT":
        severity_score += 25
    elif movement == "LOW MOVEMENT":
        severity_score += 15
    else:
        severity_score += 5

    severity_score = min(severity_score, 100)
    if severity_score >= 80:
        level = "CRITICAL"
    elif severity_score >= 60:
        level = "HIGH"
    elif severity_score >= 40:
        level = "MODERATE"
    else:
        level = "LOW"
    return severity_score, level


def generate_emergency_report(data):
    global report_path
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    report_path = os.path.join(EVIDENCE_DIR, f"emergency_report_{timestamp}.txt")

    report = f"""SAFEGUARD AI - EMERGENCY REPORT
========================================

EMERGENCY STATUS
Emergency Confirmed: YES
Time: {data.get('timestamp', 'N/A')}

PERSON ANALYSIS
Person Detected: YES
YOLO Confidence: {data.get('confidence', 0.0):.2f}
Posture: {data.get('posture', 'UNKNOWN')}
Movement: {data.get('movement', 'UNKNOWN')}

ACCIDENT SENSOR DATA
Vehicle Speed: {data.get('vehicle_speed', 'N/A')} km/h
Peak Acceleration: {data.get('peak_acceleration', 'N/A')} g
Impact Duration: {data.get('impact_duration', 'N/A')} sec
Impact Force: {data.get('impact_force', 'N/A')} kN
Vehicle Tilt: {data.get('vehicle_tilt', 'N/A')} degrees

SEVERITY
Score: {data.get('severity_score', 0)}%
Level: {data.get('severity_level', 'UNKNOWN')}

GPS LOCATION
Latitude: {data.get('latitude', 'GPS NOT AVAILABLE')}
Longitude: {data.get('longitude', 'GPS NOT AVAILABLE')}

NEAREST HOSPITAL
Name: {data.get('hospital_name') or 'Hospital Not Found'}
Phone: {data.get('hospital_phone') or 'Not available'}
Distance: {data.get('hospital_distance', 'N/A')} km

EVIDENCE
Local Photo: {data.get('photo_path') or 'NOT SAVED'}
Photo HTTPS Link: {data.get('photo_url') or 'NOT GENERATED'}
Local Video: {data.get('video_path') or 'NOT SAVED'}
Video HTTPS Link: {data.get('video_url') or 'NOT GENERATED'}

COMMUNICATION
Communication: {data.get('communication_status') or 'NOT CREATED'}
SMS: {data.get('sms_status') or 'NOT STARTED'}

ASSESSMENT
Possible accident detected.
Person appears to be unresponsive.
Immediate assistance recommended.

END OF EMERGENCY REPORT
"""

    try:
        with open(report_path, "w", encoding="utf-8") as file:
            file.write(report)
        emergency_data["report_path"] = report_path
        print("EMERGENCY REPORT SAVED:", report_path)
        return report_path
    except Exception as error:
        print("REPORT ERROR:", error)
        report_path = ""
        return ""

# ------------------------------------------------------------
# BACKGROUND WORKERS
# ------------------------------------------------------------
def get_gps_location_worker():
    global gps_thread_running, gps_completed
    gps_thread_running = True
    gps_completed = False
    try:
        print("Getting GPS location...")
        location_system = SafeGuardLocation()
        location = location_system.get_location()
        if location:
            emergency_data["latitude"] = location.get("latitude")
            emergency_data["longitude"] = location.get("longitude")
            print("GPS LOCATION RECEIVED:", emergency_data["latitude"], emergency_data["longitude"])
        else:
            print("GPS location unavailable.")
    except Exception as error:
        print("GPS ERROR:", error)
    finally:
        gps_thread_running = False
        gps_completed = True


def hospital_search_worker():
    global hospital_thread_running, hospital_search_completed
    hospital_thread_running = True
    try:
        latitude = emergency_data.get("latitude")
        longitude = emergency_data.get("longitude")
        if latitude is None or longitude is None:
            print("Hospital search skipped: GPS unavailable.")
            return

        print("=" * 70)
        print("SEARCHING FOR NEAREST HOSPITAL...")
        print("Latitude:", latitude)
        print("Longitude:", longitude)
        print("=" * 70)

        finder = SafeGuardHospitalFinder()
        search_result = finder.search_hospitals(latitude, longitude)
        print("Hospital search result:", search_result)
        selected = finder.get_nearest_hospital()

        if selected:
            emergency_data["hospital_name"] = selected.get("name", "Unknown Hospital")
            emergency_data["hospital_phone"] = selected.get("phone", "Not available")
            emergency_data["hospital_distance"] = selected.get("distance_km")
            print("NEAREST HOSPITAL FOUND:", emergency_data["hospital_name"])
        else:
            emergency_data["hospital_name"] = "Hospital Not Found"
            emergency_data["hospital_phone"] = "Not available"
            emergency_data["hospital_distance"] = None
            print("No hospital found.")
    except Exception as error:
        print("HOSPITAL SEARCH ERROR:", error)
        emergency_data["hospital_name"] = "Hospital Search Error"
        emergency_data["hospital_phone"] = "Not available"
        emergency_data["hospital_distance"] = None
    finally:
        hospital_thread_running = False
        hospital_search_completed = True


def create_sms_message():
    latitude = emergency_data.get("latitude")
    longitude = emergency_data.get("longitude")
    hospital_name = emergency_data.get("hospital_name") or "Hospital Not Found"
    hospital_phone = emergency_data.get("hospital_phone") or "Not available"
    hospital_distance = emergency_data.get("hospital_distance")
    distance_text = "Not available"
    if hospital_distance is not None:
        try:
            distance_text = f"{float(hospital_distance):.2f} km"
        except Exception:
            distance_text = str(hospital_distance)

    maps_link = "Not available"
    if latitude is not None and longitude is not None:
        maps_link = f"https://www.google.com/maps/search/?api=1&query={latitude},{longitude}"

    photo_url = emergency_data.get("photo_url") or "Not available"
    video_url = emergency_data.get("video_url") or "Not available"

    message = (
        "SAFEGUARD AI EMERGENCY ALERT\n\n"
        "ACCIDENT DETECTED\n"
        "SafeGuard AI has detected a possible vehicle accident.\n"
        "Immediate emergency assistance is required.\n\n"
        "RIDER INFORMATION\n"
        f"Rider Name: {emergency_data.get('rider_name') or RIDER_NAME}\n"
        f"Rider Phone: {emergency_data.get('rider_phone') or RIDER_PHONE}\n"
        f"Blood Group: {emergency_data.get('blood_group') or BLOOD_GROUP}\n\n"
        "ACCIDENT DETAILS\n"
        f"Time: {emergency_data.get('timestamp', 'N/A')}\n"
        f"Posture: {emergency_data.get('posture', 'UNKNOWN')}\n"
        f"Movement: {emergency_data.get('movement', 'UNKNOWN')}\n"
        f"YOLO Confidence: {float(emergency_data.get('confidence', 0.0)):.2f}\n"
        f"Severity: {emergency_data.get('severity_level', 'UNKNOWN')}\n"
        f"Severity Score: {emergency_data.get('severity_score', 0)}%\n\n"
        "ACCIDENT LOCATION\n"
        f"Latitude: {latitude}\n"
        f"Longitude: {longitude}\n"
        f"Google Maps: {maps_link}\n\n"
        "NEAREST HOSPITAL\n"
        f"Hospital: {hospital_name}\n"
        f"Hospital Phone: {hospital_phone}\n"
        f"Distance: {distance_text}\n\n"
        "PHOTO EVIDENCE\n"
        f"Photo Link: {photo_url}\n\n"
        "VIDEO EVIDENCE\n"
        f"Video Link: {video_url}\n\n"
        "ACCIDENT SENSOR DATA\n"
        f"Vehicle Speed: {emergency_data.get('vehicle_speed', 'N/A')} km/h\n"
        f"Peak Acceleration: {emergency_data.get('peak_acceleration', 'N/A')} g\n"
        f"Impact Duration: {emergency_data.get('impact_duration', 'N/A')} sec\n"
        f"Impact Force: {emergency_data.get('impact_force', 'N/A')} kN\n"
        f"Vehicle Tilt: {emergency_data.get('vehicle_tilt', 'N/A')} degrees\n\n"
        "EMERGENCY STATUS\n"
        "Rider Status: UNRESPONSIVE\n"
        "Emergency Confirmed: YES\n\n"
        "Please provide immediate medical assistance.\n\n"
        "SafeGuard AI Emergency Response System\n"
        "Prototype Emergency Alert"
    )
    return message.strip()


def communication_worker():
    global communication_thread_running
    communication_thread_running = True
    try:
        hospital = {
            "name": emergency_data.get("hospital_name", "Hospital Not Found"),
            "phone": emergency_data.get("hospital_phone", ""),
            "distance_km": emergency_data.get("hospital_distance"),
            "latitude": emergency_data.get("latitude"),
            "longitude": emergency_data.get("longitude"),
        }

        communication = SafeGuardEmergencyCommunication()
        result = communication.create_emergency_package(
            hospital=hospital,
            rider_name=emergency_data.get("rider_name", RIDER_NAME),
            rider_phone=emergency_data.get("rider_phone", RIDER_PHONE),
            blood_group=emergency_data.get("blood_group", BLOOD_GROUP),
            family_contact=FAMILY_CONTACT,
            latitude=emergency_data.get("latitude"),
            longitude=emergency_data.get("longitude"),
            posture=emergency_data.get("posture", "UNKNOWN"),
            movement=emergency_data.get("movement", "UNKNOWN"),
            speed=emergency_data.get("vehicle_speed"),
            peak_acceleration=emergency_data.get("peak_acceleration"),
            impact_duration=emergency_data.get("impact_duration"),
            impact_force=emergency_data.get("impact_force"),
            vehicle_tilt=emergency_data.get("vehicle_tilt"),
            severity=emergency_data.get("severity_score", 0),
            severity_level=emergency_data.get("severity_level", "UNKNOWN"),
            rider_status="UNRESPONSIVE",
            photo_path=emergency_data.get("photo_path", ""),
            video_path=emergency_data.get("video_path", ""),
        )

        emergency_data["communication_result"] = result or {}
        emergency_data["communication_status"] = (result or {}).get("status", "READY")
        print("COMMUNICATION PACKAGE CREATED")
    except Exception as error:
        print("COMMUNICATION ERROR:", error)
        emergency_data["communication_status"] = "COMMUNICATION ERROR"
        emergency_data["communication_result"] = {}
    finally:
        communication_thread_running = False


def sms_worker():
    global sms_started
    sms_started = True
    try:
        message = create_sms_message()
        emergency_data["sms_message"] = message

        hospital_phone = emergency_data.get("hospital_phone")
        target_number = hospital_phone or FAMILY_CONTACT
        emergency_data["sms_recipient"] = target_number

        print("=" * 70)
        print("SAFEGUARD AI - EMERGENCY SMS")
        print("SMS RECIPIENT:", target_number)
        print("COMPLETE MESSAGE:")
        print("-" * 70)
        print(message)
        print("-" * 70)

        success = send_safeguard_emergency(emergency_data)
        if success:
            emergency_data["sms_status"] = "MESSAGE READY IN PHONE"
            emergency_data["communication_status"] = "SMS COMPOSER OPENED"
            print("PHONE MESSAGING APP OPENED - PRESS SEND MANUALLY")
        else:
            emergency_data["sms_status"] = "SMS COMPOSER FAILED"
            emergency_data["communication_status"] = "SMS BRIDGE FAILED"
            print("SMS COMPOSER FAILED")
    except Exception as error:
        print("SMS WORKER ERROR:", error)
        emergency_data["sms_status"] = "SMS ERROR"
        emergency_data["communication_status"] = "SMS ERROR"
    finally:
        sms_started = False

# ------------------------------------------------------------
# UI - BUILD BEFORE FUNCTIONS THAT UPDATE WIDGETS
# ------------------------------------------------------------
header = tk.Frame(root, bg=BLACK)
header.pack(fill="x", pady=8)
tk.Label(header, text="SAFEGUARD AI", font=("Segoe UI", 22, "bold"), fg=WHITE, bg=BLACK).pack()
tk.Label(header, text="AUTONOMOUS ACCIDENT RESPONSE SYSTEM", font=("Segoe UI", 9), fg=GREY, bg=BLACK).pack()

main = tk.Frame(root, bg=BLACK)
main.pack(fill="both", expand=True, padx=18, pady=6)
main.grid_columnconfigure(0, weight=3)
main.grid_columnconfigure(1, weight=2)
main.grid_rowconfigure(0, weight=1)

camera_panel = tk.Frame(main, bg=PANEL)
camera_panel.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
tk.Label(camera_panel, text="LIVE INCIDENT CAMERA", font=("Segoe UI", 13, "bold"), fg=WHITE, bg=PANEL).pack(pady=7)
camera_display = tk.Label(camera_panel, bg=CAMERA_BG)
camera_display.pack(fill="both", expand=True, padx=10, pady=6)
camera_status = tk.Label(camera_panel, text="● CAMERA ONLINE", font=("Segoe UI", 10, "bold"), fg=GREEN, bg=PANEL)
camera_status.pack(pady=7)

ai_panel = tk.Frame(main, bg=PANEL)
ai_panel.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
tk.Label(ai_panel, text="AI ANALYSIS", font=("Segoe UI", 14, "bold"), fg=WHITE, bg=PANEL).pack(pady=10)

state_value = tk.Label(ai_panel, text="MONITORING", font=("Segoe UI", 22, "bold"), fg=GREEN, bg=PANEL)
state_value.pack(pady=3)
tk.Label(ai_panel, text="SYSTEM STATE", font=("Segoe UI", 9), fg=GREY, bg=PANEL).pack()

person_value = tk.Label(ai_panel, text="NOT DETECTED", font=("Segoe UI", 16, "bold"), fg=WHITE, bg=PANEL)
person_value.pack(pady=3)
tk.Label(ai_panel, text="PERSON", font=("Segoe UI", 9), fg=GREY, bg=PANEL).pack()

confidence_value = tk.Label(ai_panel, text="0.00", font=("Segoe UI", 13, "bold"), fg=WHITE, bg=PANEL)
confidence_value.pack(pady=2)
tk.Label(ai_panel, text="YOLO CONFIDENCE", font=("Segoe UI", 9), fg=GREY, bg=PANEL).pack()

posture_value = tk.Label(ai_panel, text="UNKNOWN", font=("Segoe UI", 21, "bold"), fg=WHITE, bg=PANEL)
posture_value.pack(pady=3)
tk.Label(ai_panel, text="POSTURE", font=("Segoe UI", 9), fg=GREY, bg=PANEL).pack()

movement_value = tk.Label(ai_panel, text="NO PERSON", font=("Segoe UI", 17, "bold"), fg=WHITE, bg=PANEL)
movement_value.pack(pady=3)
tk.Label(ai_panel, text="MOVEMENT", font=("Segoe UI", 9), fg=GREY, bg=PANEL).pack()

suspicion_value = tk.Label(ai_panel, text="0.0 / 3.0 SEC", font=("Segoe UI", 16, "bold"), fg=WHITE, bg=PANEL)
suspicion_value.pack(pady=3)
tk.Label(ai_panel, text="SUSPICION TIMER", font=("Segoe UI", 9), fg=GREY, bg=PANEL).pack()

voice_value = tk.Label(ai_panel, text="STANDBY", font=("Segoe UI", 16, "bold"), fg=WHITE, bg=PANEL)
voice_value.pack(pady=3)
tk.Label(ai_panel, text="VOICE VERIFICATION", font=("Segoe UI", 9), fg=GREY, bg=PANEL).pack()

evidence_value = tk.Label(ai_panel, text="STANDBY", font=("Segoe UI", 9, "bold"), fg=GREY, bg=PANEL, justify="left", anchor="w", wraplength=500)
evidence_value.pack(pady=5, padx=5)
tk.Label(ai_panel, text="EMERGENCY DATA", font=("Segoe UI", 9), fg=GREY, bg=PANEL).pack()

motion_value = tk.Label(ai_panel, text="0.00 px", font=("Segoe UI", 11, "bold"), fg=WHITE, bg=PANEL)
motion_value.pack(pady=5)
tk.Label(ai_panel, text="AVERAGE MOTION", font=("Segoe UI", 8), fg=GREY, bg=PANEL).pack()

fps_value = tk.Label(ai_panel, text="0 FPS", font=("Segoe UI", 11, "bold"), fg=GREY, bg=PANEL)
fps_value.pack(pady=5)

# ------------------------------------------------------------
# DASHBOARD HELPERS
# ------------------------------------------------------------
def update_emergency_dashboard():
    latitude = emergency_data.get("latitude")
    longitude = emergency_data.get("longitude")
    if latitude is not None and longitude is not None:
        gps_text = f"GPS: READY\n{float(latitude):.6f}, {float(longitude):.6f}"
    elif gps_completed:
        gps_text = "GPS: UNAVAILABLE"
    else:
        gps_text = "GPS: WAITING"

    hospital_name = emergency_data.get("hospital_name")
    hospital_phone = emergency_data.get("hospital_phone")
    hospital_distance = emergency_data.get("hospital_distance")

    if hospital_name:
        hospital_status = hospital_name
        if hospital_distance is not None:
            try:
                hospital_status += f"\n{float(hospital_distance):.2f} km"
            except Exception:
                hospital_status += f"\n{hospital_distance} km"
        if hospital_phone:
            hospital_status += f"\n☎ {hospital_phone}"
    elif hospital_search_completed:
        hospital_status = "NOT FOUND"
    elif latitude is None and gps_completed:
        hospital_status = "SKIPPED - GPS UNAVAILABLE"
    else:
        hospital_status = "SEARCHING..."

    communication_status = emergency_data.get("communication_status") or "WAITING"
    sms_status = emergency_data.get("sms_status") or "WAITING"
    photo_url = emergency_data.get("photo_url")

    if photo_url:
        photo_status = "UPLOADED"
        photo_link = photo_url
    elif emergency_data.get("photo_path"):
        photo_status = "SAVED"
        photo_link = "UPLOADING / LINK UNAVAILABLE"
    else:
        photo_status = "WAITING"
        photo_link = "WAITING..."

    if recording_active:
        video_status = "RECORDING"
    elif emergency_data.get("video_path"):
        video_status = "SAVED"
    else:
        video_status = "WAITING"

    evidence_text = (
        f"PHOTO: {photo_status}\n"
        f"PHOTO LINK:\n{photo_link}\n\n"
        f"VIDEO: {video_status}\n\n"
        f"{gps_text}\n\n"
        f"NEAREST HOSPITAL:\n{hospital_status}\n\n"
        f"COMMUNICATION:\n{communication_status}\n\n"
        f"SMS BRIDGE:\n{sms_status}"
    )
    evidence_value.config(text=evidence_text, fg=WHITE)

# ------------------------------------------------------------
# FINALIZING MAIN LOOP EXTENSIONS
# ------------------------------------------------------------


def reset_system():
  global previous_points, suspicion_start, last_voice_time, voice_active
  global emergency_locked, system_state, emergency_result
  global photo_path, video_path, report_path
  global gps_thread_running, gps_completed
  global hospital_search_completed, hospital_thread_running
  global communication_started, communication_thread_running
  global sms_started

  previous_points = None
  suspicion_start = None
  last_voice_time = 0.0
  voice_active = False
  emergency_locked = False
  system_state = "MONITORING"
  emergency_result = ""
  gps_thread_running = False
  gps_completed = False
  hospital_thread_running = False
  hospital_search_completed = False
  communication_thread_running = False
  communication_started = False
  sms_started = False
  reset_emergency_data()
  state_value.config(text="MONITORING", fg=GREEN)
  person_value.config(text="NOT DETECTED", fg=WHITE)
  posture_value.config(text="UNKNOWN", fg=WHITE)
  movement_value.config(text="NO PERSON", fg=WHITE)
  suspicion_value.config(text="0.0 / 3.0 SEC", fg=WHITE)
  voice_value.config(text="STANDBY", fg=WHITE)
  print("\nSYSTEM RESET TO MONITORING\n")

def execute_emergency_response(frame, posture, movement, confidence):
    global emergency_locked, system_state, emergency_result
    if emergency_locked:
        return

    emergency_locked = True
    system_state = "EMERGENCY CONFIRMED"
    emergency_result = "EMERGENCY"

    emergency_data["timestamp"] = datetime.now().strftime("%d-%b-%Y %H:%M:%S")
    emergency_data["posture"] = posture
    emergency_data["movement"] = movement
    emergency_data["confidence"] = confidence

    saved_photo = save_accident_photo(frame)
    emergency_data["photo_path"] = saved_photo

    if saved_photo:
        try:
            upload = evidence_generator.upload_photo(saved_photo)
            if upload and upload.get("status") == "UPLOADED":
                emergency_data["photo_url"] = upload.get("url", "")
                print("PHOTO EVIDENCE LINK GENERATED:", emergency_data["photo_url"])
            else:
                print("Photo upload failed.")
        except Exception as error:
            print("PHOTO UPLOAD ERROR:", error)

    start_video_recording(frame)

    sensor_data = get_sensor_data()
    emergency_data.update(sensor_data)
    score, level = calculate_severity(sensor_data, movement)
    emergency_data["severity_score"] = score
    emergency_data["severity_level"] = level

    state_value.config(text="EMERGENCY CONFIRMED", fg=RED)
    evidence_value.config(text="PHOTO PROCESSED\nWAITING FOR GPS...", fg=RED)
    voice_value.config(text="NO RESPONSE", fg=RED)

    if not gps_thread_running:
        threading.Thread(target=get_gps_location_worker, daemon=True).start()

    generate_emergency_report(emergency_data)
    root.after(200, process_emergency_background_tasks)


def process_emergency_background_tasks():
    global communication_started

    if not emergency_locked:
        return

    # Start hospital search once GPS is available.
    if (not hospital_search_completed and not hospital_thread_running
            and emergency_data.get("latitude") is not None
            and emergency_data.get("longitude") is not None):
        threading.Thread(target=hospital_search_worker, daemon=True).start()

    # If GPS has completed but no location was available, allow communication
    # to continue instead of waiting forever for a hospital search.
    hospital_ready = hospital_search_completed or (
        gps_completed and emergency_data.get("latitude") is None
    )

    if hospital_ready and not communication_thread_running and not communication_started:
        communication_started = True
        threading.Thread(target=communication_worker, daemon=True).start()

    if (communication_started and not communication_thread_running
            and not sms_started and not emergency_data.get("sms_status")):
        threading.Thread(target=sms_worker, daemon=True).start()

    update_emergency_dashboard()

    if emergency_locked:
        root.after(500, process_emergency_background_tasks)


def perform_voice_verification(frame, posture, movement, confidence):
    global voice_active
    if voice_active or emergency_locked:
        return

    voice_active = True
    voice_value.config(text="ACTIVE", fg=YELLOW)
    state_value.config(text="VOICE VERIFICATION", fg=YELLOW)
    print("VOICE VERIFICATION STARTED")

    result_holder = {"result": None, "completed": False}

    def voice_worker():
        try:
            result_holder["result"] = voice.verify_rider()
        except Exception as error:
            print("VOICE VERIFICATION ERROR:", error)
            # Fail-safe for the prototype: if verification itself errors,
            # treat it as no satisfactory response.
            result_holder["result"] = "EMERGENCY"
        finally:
            result_holder["completed"] = True

    threading.Thread(target=voice_worker, daemon=True).start()

    def check_voice_result():
        global voice_active, emergency_result, last_voice_time, suspicion_start, system_state
        if not result_holder["completed"]:
            root.after(100, check_voice_result)
            return

        emergency_result = result_holder["result"]
        last_voice_time = time.time()
        voice_active = False

        if emergency_result == "SAFE":
            system_state = "RIDER SAFE"
            state_value.config(text="RIDER SAFE", fg=GREEN)
            voice_value.config(text="RIDER SAFE", fg=GREEN)
            suspicion_start = None
            print("RIDER VERIFIED SAFE - EMERGENCY CANCELLED")
            return

        print("VOICE VERIFICATION FAILED - EMERGENCY CONFIRMED")
        voice_value.config(text="NO RESPONSE", fg=RED)
        execute_emergency_response(frame, posture, movement, confidence)

    root.after(100, check_voice_result)


def display_frame(output):
    output = cv2.cvtColor(output, cv2.COLOR_BGR2RGB)
    display_width = camera_display.winfo_width()
    display_height = camera_display.winfo_height()

    if display_width > 10 and display_height > 10:
        height, width = output.shape[:2]
        ratio = min(display_width / width, display_height / height)
        new_width = max(int(width * ratio), 1)
        new_height = max(int(height * ratio), 1)
        output = cv2.resize(output, (new_width, new_height))

    image = Image.fromarray(output)
    photo = ImageTk.PhotoImage(image=image)
    camera_display.config(image=photo)
    camera_display.image = photo

# ------------------------------------------------------------
# RESET BUTTON
# ------------------------------------------------------------
reset_button = tk.Button(
    ai_panel,
    text="RESET SYSTEM",
    font=("Segoe UI", 10, "bold"),
    fg=WHITE,
    bg="#222222",
    activebackground="#444444",
    activeforeground=WHITE,
    command=reset_system,
    relief="flat",
    padx=12,
    pady=5,
)
reset_button.pack(pady=12)

# ------------------------------------------------------------
# MAIN DASHBOARD LOOP
# ------------------------------------------------------------
def update_dashboard():
    global previous_points, suspicion_start, system_state
    global previous_time, current_frame, current_fps

    success, frame = camera.read()
    if not success:
        camera_status.config(text="● CAMERA ERROR", fg=RED)
        root.after(DASHBOARD_INTERVAL, update_dashboard)
        return

    camera_status.config(text="● CAMERA ONLINE", fg=GREEN)
    frame = cv2.flip(frame, 1)
    current_frame = frame.copy()
    update_video_recording(frame)

    if emergency_locked:
        output = frame.copy()
        cv2.putText(output, "EMERGENCY CONFIRMED", (30, 80), cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
        if recording_active:
            cv2.putText(output, "RECORDING EVIDENCE...", (30, 125), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
        display_frame(output)
        root.after(DASHBOARD_INTERVAL, update_dashboard)
        return

    try:
        results = model(frame, conf=CONFIDENCE, verbose=False)
        result = results[0]
    except Exception as error:
        print("YOLO ERROR:", error)
        root.after(DASHBOARD_INTERVAL, update_dashboard)
        return

    person_detected = False
    confidence = 0.0
    posture = "UNKNOWN"
    movement_status = "NO PERSON"
    average_movement = 0.0

    person, confidence = select_best_person(result)
    if person is not None and len(person) >= 17:
        person_detected = True
        posture = calculate_posture(person)
        movement = calculate_movement(person, previous_points)
        previous_points = person.clone() if hasattr(person, "clone") else person
        movement_history.append(movement)
        average_movement = sum(movement_history) / len(movement_history)

        if average_movement >= MOVING_THRESHOLD:
            movement_status = "MOVING"
        elif average_movement >= LOW_MOVEMENT_THRESHOLD:
            movement_status = "LOW MOVEMENT"
        else:
            movement_status = "NO MOVEMENT"
    else:
        previous_points = None
        movement_history.clear()
        suspicion_start = None

    suspicious_condition = (
        person_detected
        and posture == "LYING"
        and movement_status in ["LOW MOVEMENT", "NO MOVEMENT"]
    )

    if suspicious_condition:
        if suspicion_start is None:
            suspicion_start = time.time()
        elapsed = time.time() - suspicion_start
        suspicion_value.config(
            text=f"{min(elapsed, SUSPICION_TIME):.1f} / {SUSPICION_TIME:.1f} SEC",
            fg=YELLOW,
        )
        system_state = "SUSPICION" if elapsed < SUSPICION_TIME else "VOICE VERIFICATION"
    else:
        suspicion_start = None
        suspicion_value.config(text="0.0 / 3.0 SEC", fg=WHITE)
        if not voice_active:
            system_state = "MONITORING"

    if (
        suspicious_condition
        and suspicion_start is not None
        and time.time() - suspicion_start >= SUSPICION_TIME
        and not voice_active
        and time.time() - last_voice_time >= VOICE_COOLDOWN
    ):
        perform_voice_verification(frame.copy(), posture, movement_status, confidence)

    if person_detected:
        person_value.config(text="DETECTED")
        confidence_value.config(text=f"{confidence:.2f}")
        posture_value.config(text=posture)
        movement_value.config(text=movement_status)
        motion_value.config(text=f"{average_movement:.2f} px")
    else:
        person_value.config(text="NOT DETECTED")
        confidence_value.config(text="0.00")
        posture_value.config(text="UNKNOWN")
        movement_value.config(text="NO PERSON")
        motion_value.config(text="0.00 px")

    state_color = {
        "MONITORING": GREEN,
        "SUSPICION": YELLOW,
        "VOICE VERIFICATION": YELLOW,
        "RIDER SAFE": GREEN,
        "EMERGENCY CONFIRMED": RED,
    }.get(system_state, WHITE)
    state_value.config(text=system_state, fg=state_color)

    output = result.plot() if person_detected else frame.copy()

    current_time = time.time()
    fps = 1.0 / max(current_time - previous_time, 0.001)
    previous_time = current_time
    current_fps = fps
    fps_value.config(text=f"{fps:.1f} FPS")

    display_frame(output)
    root.after(DASHBOARD_INTERVAL, update_dashboard)

# ------------------------------------------------------------
# EXIT
# ------------------------------------------------------------
def close_program(event=None):
    print("Stopping SafeGuard AI...")
    try:
        if video_writer is not None:
            stop_video_recording()
    except Exception:
        pass
    try:
        camera.release()
    except Exception:
        pass
    root.destroy()

root.bind("<Escape>", close_program)
root.protocol("WM_DELETE_WINDOW", close_program)

print("SafeGuard dashboard starting...")
print("Press ESC to exit.")
print("Use RESET SYSTEM after an emergency.")
print()

update_dashboard()
root.mainloop()
