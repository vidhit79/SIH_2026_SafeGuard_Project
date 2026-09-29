import cv2
import math
import time
from collections import deque
from ultralytics import YOLO


# ============================================================
# SAFEGUARD AI
# PHASE 4 - ACCIDENT SUSPICION ENGINE
# ============================================================

MODEL_PATH = "yolo11n-pose.pt"

CONFIDENCE = 0.5

# Movement thresholds
NO_MOVEMENT_THRESHOLD = 2.5
LOW_MOVEMENT_THRESHOLD = 8.0

# How long suspicious conditions must persist
ACCIDENT_CONFIRMATION_TIME = 3.0

# Smoothing
MOVEMENT_HISTORY_SIZE = 10


# ============================================================
# LOAD MODEL
# ============================================================

print("=" * 65)
print("          SAFEGUARD AI - ACCIDENT ENGINE")
print("=" * 65)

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
print()
print("SafeGuard Accident Engine started.")
print("Press Q to quit.")
print("=" * 65)


# ============================================================
# STATE VARIABLES
# ============================================================

previous_points = None

movement_history = deque(
    maxlen=MOVEMENT_HISTORY_SIZE
)

suspicion_start = None

state = "NORMAL"


# ============================================================
# HELPER FUNCTIONS
# ============================================================

def distance(p1, p2):

    return math.sqrt(
        (p1[0] - p2[0]) ** 2 +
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
        math.atan2(abs(dx), abs(dy))
    )

    return angle


# ============================================================
# MAIN LOOP
# ============================================================

while True:

    success, frame = camera.read()

    if not success:

        print("ERROR: Camera frame unavailable.")
        break


    output = frame.copy()


    # ========================================================
    # YOLO POSE
    # ========================================================

    results = model(
        frame,
        conf=CONFIDENCE,
        verbose=False
    )


    person_detected = False

    movement_score = 0

    average_movement = 0

    posture = "UNKNOWN"

    movement_status = "NO PERSON"

    suspicion_score = 0


    # ========================================================
    # PERSON PROCESSING
    # ========================================================

    if (
        results[0].keypoints is not None
        and len(results[0].keypoints.xy) > 0
    ):

        person_detected = True

        person = results[0].keypoints.xy[0]


        # ----------------------------------------------------
        # BODY KEYPOINTS
        # ----------------------------------------------------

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


        # ----------------------------------------------------
        # CENTERS
        # ----------------------------------------------------

        shoulder_center = midpoint(
            left_shoulder,
            right_shoulder
        )

        hip_center = midpoint(
            left_hip,
            right_hip
        )

        knee_center = midpoint(
            left_knee,
            right_knee
        )

        ankle_center = midpoint(
            left_ankle,
            right_ankle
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

                # Ignore tracking outliers
                if d < 100:

                    distances.append(d)


            if distances:

                movement_score = (
                    sum(distances)
                    /
                    len(distances)
                )


        previous_points = current_points


        movement_history.append(
            movement_score
        )


        if movement_history:

            average_movement = (
                sum(movement_history)
                /
                len(movement_history)
            )


        # ----------------------------------------------------
        # MOVEMENT STATE
        # ----------------------------------------------------

        if average_movement >= LOW_MOVEMENT_THRESHOLD:

            movement_status = "MOVING"

        elif average_movement >= NO_MOVEMENT_THRESHOLD:

            movement_status = "LOW MOVEMENT"

        else:

            movement_status = "NO MOVEMENT"


        # ====================================================
        # POSTURE / BODY ORIENTATION
        # ====================================================

        torso_angle = angle_from_vertical(
            shoulder_center,
            hip_center
        )


        # Body bounding box
        points = current_points

        min_x = min(
            p[0] for p in points
        )

        max_x = max(
            p[0] for p in points
        )

        min_y = min(
            p[1] for p in points
        )

        max_y = max(
            p[1] for p in points
        )


        body_width = max_x - min_x

        body_height = max_y - min_y


        if body_height > 10:

            aspect_ratio = (
                body_width /
                body_height
            )

        else:

            aspect_ratio = 0


        # ----------------------------------------------------
        # Lying estimation
        # ----------------------------------------------------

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
        # ACCIDENT SUSPICION SCORE
        # ====================================================

        # Possible lying posture
        if posture == "LYING":

            suspicion_score += 2


        # Very low movement
        if movement_status == "NO MOVEMENT":

            suspicion_score += 2

        elif movement_status == "LOW MOVEMENT":

            suspicion_score += 1


        # ====================================================
        # SUSPICION STATE MACHINE
        # ====================================================

        if suspicion_score >= 4:

            if suspicion_start is None:

                suspicion_start = time.time()

            elapsed = (
                time.time()
                -
                suspicion_start
            )


            if elapsed >= ACCIDENT_CONFIRMATION_TIME:

                state = "POSSIBLE ACCIDENT"

            else:

                state = "VERIFYING"


        else:

            suspicion_start = None

            state = "MONITORING"


    else:

        # ----------------------------------------------------
        # No person
        # ----------------------------------------------------

        previous_points = None

        movement_history.clear()

        suspicion_start = None

        state = "NORMAL"


    # ========================================================
    # DRAW PERSON / POSE
    # ========================================================

    if person_detected:

        output = results[0].plot()


    # ========================================================
    # INFORMATION PANEL
    # ========================================================

    cv2.rectangle(
        output,
        (10, 10),
        (560, 220),
        (0, 0, 0),
        -1
    )


    cv2.putText(
        output,
        "SAFEGUARD AI",
        (25, 42),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.85,
        (0, 255, 255),
        2
    )


    cv2.putText(
        output,
        f"STATE: {state}",
        (25, 78),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.72,
        (0, 255, 0),
        2
    )


    cv2.putText(
        output,
        f"POSTURE: {posture}",
        (25, 112),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )


    cv2.putText(
        output,
        f"MOVEMENT: {movement_status}",
        (25, 145),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )


    cv2.putText(
        output,
        f"SUSPICION SCORE: {suspicion_score}/4",
        (25, 178),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )


    cv2.putText(
        output,
        f"MOTION: {average_movement:.2f}px",
        (25, 210),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.60,
        (255, 255, 255),
        2
    )


    # ========================================================
    # DISPLAY
    # ========================================================

    cv2.imshow(
        "SafeGuard AI - Accident Engine",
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
print("SafeGuard Accident Engine stopped.")