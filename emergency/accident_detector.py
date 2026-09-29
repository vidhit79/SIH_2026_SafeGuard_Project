import cv2
import math
import time
import sys
import os

from collections import deque
from ultralytics import YOLO


# ============================================================
# SAFEGUARD AI
# PHASE 7 - MOVEMENT + VOICE VERIFICATION
# ============================================================


# ============================================================
# PROJECT PATH
# ============================================================

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

sys.path.insert(0, PROJECT_ROOT)


# ============================================================
# VOICE MODULE
# ============================================================

from voice.voice_module import SafeGuardVoice


# ============================================================
# SETTINGS
# ============================================================

MODEL_PATH = "yolo11n-pose.pt"

CONFIDENCE = 0.5


# ------------------------------------------------------------
# MOVEMENT THRESHOLDS
# ------------------------------------------------------------

NO_MOVEMENT_THRESHOLD = 2.5

LOW_MOVEMENT_THRESHOLD = 8.0


# ------------------------------------------------------------
# IMPORTANT:
# LOW / NO MOVEMENT MUST CONTINUE FOR 5 SECONDS
# ------------------------------------------------------------

LOW_MOVEMENT_CONFIRMATION_TIME = 5.0


# ------------------------------------------------------------
# MOVEMENT SMOOTHING
# ------------------------------------------------------------

MOVEMENT_HISTORY_SIZE = 10


# ------------------------------------------------------------
# AFTER VOICE VERIFICATION
# WAIT BEFORE ALLOWING ANOTHER TRIGGER
# ------------------------------------------------------------

ACCIDENT_COOLDOWN = 10.0


# ============================================================
# START SYSTEM
# ============================================================

print("=" * 70)
print("        SAFEGUARD AI - ACCIDENT + VOICE SYSTEM")
print("=" * 70)


# ============================================================
# LOAD YOLO POSE MODEL
# ============================================================

print("Loading YOLO Pose model...")

model = YOLO(MODEL_PATH)

print("Pose model: ONLINE")


# ============================================================
# CAMERA
# ============================================================

camera = cv2.VideoCapture(0)


if not camera.isOpened():

    print("ERROR: Camera could not be opened.")

    exit()


print("Camera: ONLINE")


# ============================================================
# VOICE SYSTEM
# ============================================================

print()
print("Initializing SafeGuard voice system...")


try:

    voice = SafeGuardVoice()

    print("Voice system: ONLINE")


except Exception as error:

    print()
    print("ERROR: Voice system could not start.")
    print(error)

    camera.release()

    exit()


# ============================================================
# READY
# ============================================================

print()
print("SafeGuard Accident + Voice System started.")
print()
print("Logic:")
print("LOW MOVEMENT / NO MOVEMENT >= 5 seconds")
print("        -> SUSPICIOUS")
print("        -> VOICE VERIFICATION")
print()
print("Press Q to quit.")
print("=" * 70)


# ============================================================
# STATE VARIABLES
# ============================================================

previous_points = None


movement_history = deque(
    maxlen=MOVEMENT_HISTORY_SIZE
)


# ------------------------------------------------------------
# LOW MOVEMENT TIMER
# ------------------------------------------------------------

low_movement_start = None


low_movement_duration = 0.0


# ------------------------------------------------------------
# VOICE STATE
# ------------------------------------------------------------

voice_verification_active = False


emergency_result = ""


last_voice_time = 0


# ------------------------------------------------------------
# CURRENT STATE
# ------------------------------------------------------------

state = "NORMAL"


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def distance(p1, p2):

    return math.sqrt(
        (p1[0] - p2[0]) ** 2
        +
        (p1[1] - p2[1]) ** 2
    )


def midpoint(p1, p2):

    return (
        (p1[0] + p2[0]) / 2,
        (p1[1] + p2[1]) / 2
    )


def angle_from_vertical(p1, p2):

    dx = p2[0] - p1[0]

    dy = p2[1] - p1[1]

    angle = math.degrees(
        math.atan2(
            abs(dx),
            abs(dy)
        )
    )

    return angle


# ============================================================
# MAIN LOOP
# ============================================================

while True:

    # ========================================================
    # READ CAMERA
    # ========================================================

    success, frame = camera.read()


    if not success:

        print("ERROR: Camera frame unavailable.")

        break


    output = frame.copy()


    # ========================================================
    # DEFAULT VALUES
    # ========================================================

    person_detected = False


    movement_score = 0


    average_movement = 0


    posture = "UNKNOWN"


    movement_status = "NO PERSON"


    suspicion_score = 0


    # ========================================================
    # YOLO POSE DETECTION
    # ========================================================

    results = model(
        frame,
        conf=CONFIDENCE,
        verbose=False
    )


    # ========================================================
    # PERSON DETECTED
    # ========================================================

    if (
        results[0].keypoints is not None
        and len(results[0].keypoints.xy) > 0
    ):

        person_detected = True


        person = results[0].keypoints.xy[0]


        # ====================================================
        # BODY KEYPOINTS
        # ====================================================

        nose = (
            float(person[0][0]),
            float(person[0][1])
        )


        left_shoulder = (
            float(person[5][0]),
            float(person[5][1])
        )


        right_shoulder = (
            float(person[6][0]),
            float(person[6][1])
        )


        left_hip = (
            float(person[11][0]),
            float(person[11][1])
        )


        right_hip = (
            float(person[12][0]),
            float(person[12][1])
        )


        left_knee = (
            float(person[13][0]),
            float(person[13][1])
        )


        right_knee = (
            float(person[14][0]),
            float(person[14][1])
        )


        left_ankle = (
            float(person[15][0]),
            float(person[15][1])
        )


        right_ankle = (
            float(person[16][0]),
            float(person[16][1])
        )


        # ====================================================
        # BODY CENTERS
        # ====================================================

        shoulder_center = midpoint(
            left_shoulder,
            right_shoulder
        )


        hip_center = midpoint(
            left_hip,
            right_hip
        )


        # ====================================================
        # MOVEMENT ANALYSIS
        # ====================================================

        current_points = [

            nose,

            left_shoulder,
            right_shoulder,

            left_hip,
            right_hip,

            left_knee,
            right_knee,

            left_ankle,
            right_ankle

        ]


        # ----------------------------------------------------
        # Compare with previous frame
        # ----------------------------------------------------

        if previous_points is not None:

            distances = []


            for current, previous in zip(
                current_points,
                previous_points
            ):

                d = distance(
                    current,
                    previous
                )


                # Ignore extreme tracking jumps

                if d < 100:

                    distances.append(d)


            if distances:

                movement_score = (
                    sum(distances)
                    /
                    len(distances)
                )


        previous_points = current_points


        # ====================================================
        # MOVEMENT SMOOTHING
        # ====================================================

        movement_history.append(
            movement_score
        )


        if movement_history:

            average_movement = (
                sum(movement_history)
                /
                len(movement_history)
            )


        # ====================================================
        # MOVEMENT CLASSIFICATION
        # ====================================================

        if average_movement >= LOW_MOVEMENT_THRESHOLD:

            movement_status = "MOVING"


        elif average_movement >= NO_MOVEMENT_THRESHOLD:

            movement_status = "LOW MOVEMENT"


        else:

            movement_status = "NO MOVEMENT"


        # ====================================================
        # POSTURE ANALYSIS
        # ====================================================

        torso_angle = angle_from_vertical(
            shoulder_center,
            hip_center
        )


        # ----------------------------------------------------
        # Body bounding box
        # ----------------------------------------------------

        points = current_points


        min_x = min(
            p[0]
            for p in points
        )


        max_x = max(
            p[0]
            for p in points
        )


        min_y = min(
            p[1]
            for p in points
        )


        max_y = max(
            p[1]
            for p in points
        )


        body_width = (
            max_x - min_x
        )


        body_height = (
            max_y - min_y
        )


        if body_height > 10:

            aspect_ratio = (
                body_width
                /
                body_height
            )

        else:

            aspect_ratio = 0


        # ====================================================
        # POSTURE CLASSIFICATION
        # ====================================================

        if (
            torso_angle > 55
            and aspect_ratio > 1.05
        ):

            posture = "LYING"


        elif (
            torso_angle < 30
            and body_height > body_width * 1.15
        ):

            posture = "STANDING"


        elif torso_angle < 45:

            posture = "SITTING"


        else:

            posture = "UNKNOWN"


        # ====================================================
        # LOW MOVEMENT TIMER
        # ====================================================

        if movement_status in [
            "LOW MOVEMENT",
            "NO MOVEMENT"
        ]:

            # Start timer

            if low_movement_start is None:

                low_movement_start = time.time()


            # Calculate duration

            low_movement_duration = (
                time.time()
                -
                low_movement_start
            )


        else:

            # Person is moving normally
            # Reset timer

            low_movement_start = None

            low_movement_duration = 0.0


        # ====================================================
        # SUSPICION SCORE
        # ====================================================

        suspicion_score = 0


        # Lying gives additional evidence

        if posture == "LYING":

            suspicion_score += 2


        # No movement

        if movement_status == "NO MOVEMENT":

            suspicion_score += 2


        # Low movement

        elif movement_status == "LOW MOVEMENT":

            suspicion_score += 1


        # ====================================================
        # SUSPICION DECISION
        # ====================================================

        if (
            low_movement_duration
            >=
            LOW_MOVEMENT_CONFIRMATION_TIME
        ):

            state = "SUSPICIOUS"


        else:

            if not voice_verification_active:

                state = "MONITORING"


    else:

        # ====================================================
        # NO PERSON
        # ====================================================

        previous_points = None


        movement_history.clear()


        low_movement_start = None


        low_movement_duration = 0.0


        if not voice_verification_active:

            state = "NORMAL"


    # ========================================================
    # ACCIDENT / SUSPICIOUS → VOICE VERIFICATION
    # ========================================================

    if (
        state == "SUSPICIOUS"

        and not voice_verification_active

        and (
            time.time()
            -
            last_voice_time
        )
        >
        ACCIDENT_COOLDOWN
    ):


        # ----------------------------------------------------
        # LOCK SYSTEM
        # ----------------------------------------------------

        voice_verification_active = True


        print()
        print("=" * 70)
        print("⚠️ SUSPICIOUS CONDITION DETECTED")
        print("=" * 70)


        print(
            f"Posture: {posture}"
        )


        print(
            f"Movement: {movement_status}"
        )


        print(
            f"Low movement duration: "
            f"{low_movement_duration:.1f} seconds"
        )


        print(
            f"Suspicion score: "
            f"{suspicion_score}/4"
        )


        print()
        print("🔊 Starting voice verification...")
        print("=" * 70)


        # ====================================================
        # VOICE VERIFICATION
        # ====================================================

        emergency_result = (
            voice.verify_rider()
        )


        # ----------------------------------------------------
        # Save time of last verification
        # ----------------------------------------------------

        last_voice_time = time.time()


        # ====================================================
        # PROCESS RESULT
        # ====================================================

        if emergency_result == "SAFE":

            state = "RIDER SAFE"


            print()
            print("=" * 70)
            print("🟢 RIDER VERIFIED SAFE")
            print("🟢 EMERGENCY CANCELLED")
            print("=" * 70)


        else:

            state = "EMERGENCY CONFIRMED"


            print()
            print("=" * 70)
            print("🚨 EMERGENCY CONFIRMED")
            print("🚨 MOVING TO EMERGENCY RESPONSE")
            print("=" * 70)


        # ----------------------------------------------------
        # Reset
        # ----------------------------------------------------

        voice_verification_active = False


        low_movement_start = None


        low_movement_duration = 0.0


    # ========================================================
    # DRAW YOLO POSE
    # ========================================================

    if person_detected:

        output = results[0].plot()


    # ========================================================
    # INFORMATION PANEL
    # ========================================================

    cv2.rectangle(
        output,
        (10, 10),
        (650, 330),
        (0, 0, 0),
        -1
    )


    # ========================================================
    # TITLE
    # ========================================================

    cv2.putText(
        output,
        "SAFEGUARD AI",
        (25, 42),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.85,
        (0, 255, 255),
        2
    )


    # ========================================================
    # STATE
    # ========================================================

    cv2.putText(
        output,
        f"STATE: {state}",
        (25, 78),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.72,
        (0, 255, 0),
        2
    )


    # ========================================================
    # PERSON
    # ========================================================

    person_status = (
        "DETECTED"
        if person_detected
        else
        "NOT DETECTED"
    )


    cv2.putText(
        output,
        f"PERSON: {person_status}",
        (25, 112),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )


    # ========================================================
    # POSTURE
    # ========================================================

    cv2.putText(
        output,
        f"POSTURE: {posture}",
        (25, 146),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )


    # ========================================================
    # MOVEMENT
    # ========================================================

    cv2.putText(
        output,
        f"MOVEMENT: {movement_status}",
        (25, 180),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )


    # ========================================================
    # MOVEMENT TIME
    # ========================================================

    cv2.putText(
        output,
        f"LOW/NO MOVEMENT: "
        f"{low_movement_duration:.1f}s / 5.0s",
        (25, 214),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.60,
        (255, 255, 255),
        2
    )


    # ========================================================
    # SUSPICION SCORE
    # ========================================================

    cv2.putText(
        output,
        f"SUSPICION SCORE: "
        f"{suspicion_score}/4",
        (25, 248),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )


    # ========================================================
    # MOTION
    # ========================================================

    cv2.putText(
        output,
        f"MOTION: "
        f"{average_movement:.2f}px",
        (25, 282),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.60,
        (255, 255, 255),
        2
    )


    # ========================================================
    # VOICE STATUS
    # ========================================================

    if voice_verification_active:

        voice_status = "VOICE: ACTIVE"


    elif emergency_result == "EMERGENCY":

        voice_status = "VOICE: EMERGENCY"


    elif emergency_result == "SAFE":

        voice_status = "VOICE: RIDER SAFE"


    else:

        voice_status = "VOICE: STANDBY"


    cv2.putText(
        output,
        voice_status,
        (25, 316),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )


    # ========================================================
    # DISPLAY
    # ========================================================

    cv2.imshow(
        "SafeGuard AI - Accident + Voice",
        output
    )


    # ========================================================
    # QUIT
    # ========================================================

    if cv2.waitKey(1) & 0xFF == ord("q"):

        break


# ============================================================
# CLEANUP
# ============================================================

camera.release()

cv2.destroyAllWindows()


print()
print("=" * 70)
print("SafeGuard Accident + Voice System stopped.")
print("=" * 70)