import cv2
import math
from collections import deque
from ultralytics import YOLO


# ============================================================
# SAFEGUARD AI
# PHASE 2 - ROBUST POSTURE CLASSIFICATION
#
# Primary: Front / near-front view
# Secondary: Side view
# Output:
#   STANDING
#   SITTING
#   LYING
#   UNKNOWN
# ============================================================


MODEL_PATH = "yolo11n-pose.pt"

CONFIDENCE_THRESHOLD = 0.50

# Number of recent posture predictions used for smoothing
HISTORY_SIZE = 8


# ------------------------------------------------------------
# Load model
# ------------------------------------------------------------

print("=" * 60)
print("       SAFEGUARD AI - POSTURE CLASSIFICATION")
print("=" * 60)

print("Loading pose model...")

model = YOLO(MODEL_PATH)

print("Pose model: ONLINE")


# ------------------------------------------------------------
# Camera
# ------------------------------------------------------------

camera = cv2.VideoCapture(0)

if not camera.isOpened():

    print("ERROR: Camera could not be opened.")
    exit()

print("Camera: ONLINE")
print()
print("Tests:")
print("1. Stand")
print("2. Sit")
print("3. Lie down safely")
print("4. Try a side view")
print()
print("Press Q to quit.")
print("=" * 60)


# ------------------------------------------------------------
# Posture history
# ------------------------------------------------------------

posture_history = deque(maxlen=HISTORY_SIZE)


# ------------------------------------------------------------
# Helper functions
# ------------------------------------------------------------

def point_distance(p1, p2):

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

    """
    Returns the angle of the line p1 -> p2
    relative to the vertical axis.

    0°   = vertical
    90°  = horizontal
    """

    dx = p2[0] - p1[0]
    dy = p2[1] - p1[1]

    angle = math.degrees(math.atan2(abs(dx), abs(dy)))

    return angle


def get_point(person, index):

    """
    Safely retrieve a pose keypoint.
    """

    x = float(person[index][0])
    y = float(person[index][1])

    return (x, y)


# ------------------------------------------------------------
# Main loop
# ------------------------------------------------------------

while True:

    success, frame = camera.read()

    if not success:

        print("ERROR: Camera frame unavailable.")
        break


    # --------------------------------------------------------
    # Pose inference
    # --------------------------------------------------------

    results = model(
        frame,
        conf=CONFIDENCE_THRESHOLD,
        verbose=False
    )


    output = frame.copy()


    posture = "UNKNOWN"
    confidence = 0
    view_type = "UNKNOWN"


    # --------------------------------------------------------
    # Check keypoints
    # --------------------------------------------------------

    if results[0].keypoints is not None:

        if len(results[0].keypoints.xy) > 0:

            person = results[0].keypoints.xy[0]


            # ------------------------------------------------
            # Required keypoints
            #
            # 5  = left shoulder
            # 6  = right shoulder
            # 11 = left hip
            # 12 = right hip
            # 13 = left knee
            # 14 = right knee
            # 15 = left ankle
            # 16 = right ankle
            # ------------------------------------------------


            ls = get_point(person, 5)
            rs = get_point(person, 6)

            lh = get_point(person, 11)
            rh = get_point(person, 12)

            lk = get_point(person, 13)
            rk = get_point(person, 14)

            la = get_point(person, 15)
            ra = get_point(person, 16)


            # ------------------------------------------------
            # Body centers
            # ------------------------------------------------

            shoulder_center = midpoint(ls, rs)

            hip_center = midpoint(lh, rh)

            knee_center = midpoint(lk, rk)

            ankle_center = midpoint(la, ra)


            # ------------------------------------------------
            # Basic body dimensions
            # ------------------------------------------------

            shoulder_width = point_distance(ls, rs)

            hip_width = point_distance(lh, rh)

            torso_length = point_distance(
                shoulder_center,
                hip_center
            )

            leg_length = point_distance(
                hip_center,
                ankle_center
            )


            # ------------------------------------------------
            # Body bounding box
            # ------------------------------------------------

            points = [
                ls, rs,
                lh, rh,
                lk, rk,
                la, ra
            ]

            min_x = min(p[0] for p in points)
            max_x = max(p[0] for p in points)

            min_y = min(p[1] for p in points)
            max_y = max(p[1] for p in points)


            body_width = max_x - min_x
            body_height = max_y - min_y


            if body_height > 10:

                aspect_ratio = body_width / body_height

            else:

                aspect_ratio = 0


            # ------------------------------------------------
            # Torso angle
            # ------------------------------------------------

            torso_angle = angle_from_vertical(
                shoulder_center,
                hip_center
            )


            # ------------------------------------------------
            # Estimate camera view
            #
            # Front view usually has relatively visible
            # shoulder/hip width.
            #
            # Side view usually has a narrower shoulder
            # structure.
            # ------------------------------------------------

            if shoulder_width > 20:

                shoulder_ratio = (
                    shoulder_width /
                    max(torso_length, 1)
                )

                if shoulder_ratio > 0.35:

                    view_type = "FRONT"

                else:

                    view_type = "SIDE"


            # ------------------------------------------------
            # POSTURE CLASSIFICATION
            # ------------------------------------------------

            # LYING
            #
            # Body becomes more horizontal and the bounding
            # box tends to become wider than tall.
            # ------------------------------------------------

            if (
                torso_angle > 55
                and aspect_ratio > 1.05
            ):

                posture = "LYING"

                confidence = 90


            # STANDING
            #
            # Torso is mostly vertical and body is tall.
            # ------------------------------------------------

            elif (
                torso_angle < 30
                and body_height > body_width * 1.15
            ):

                posture = "STANDING"

                confidence = 90


            # SITTING
            #
            # Torso remains relatively vertical but legs
            # are folded, reducing body height.
            # ------------------------------------------------

            elif (
                torso_angle < 45
                and body_height <= body_width * 1.15
            ):

                posture = "SITTING"

                confidence = 75


            # ------------------------------------------------
            # UNKNOWN
            # ------------------------------------------------

            else:

                posture = "UNKNOWN"

                confidence = 40


            # ------------------------------------------------
            # Add prediction to history
            # ------------------------------------------------

            posture_history.append(posture)


    # --------------------------------------------------------
    # Temporal smoothing
    # --------------------------------------------------------

    if len(posture_history) >= 4:

        counts = {}

        for p in posture_history:

            counts[p] = counts.get(p, 0) + 1


        dominant_posture = max(
            counts,
            key=counts.get
        )


        dominant_count = counts[dominant_posture]


        # Require majority agreement
        if dominant_count >= 4:

            posture = dominant_posture


    # --------------------------------------------------------
    # Emergency-style display
    # --------------------------------------------------------

    cv2.rectangle(
        output,
        (10, 10),
        (500, 145),
        (0, 0, 0),
        -1
    )


    cv2.putText(
        output,
        "SAFEGUARD AI",
        (20, 40),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 255),
        2
    )


    cv2.putText(
        output,
        f"POSTURE: {posture}",
        (20, 75),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.75,
        (0, 255, 0),
        2
    )


    cv2.putText(
        output,
        f"VIEW: {view_type}",
        (20, 105),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2
    )


    cv2.putText(
        output,
        f"CONFIDENCE: {confidence}%",
        (20, 130),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2
    )


    # --------------------------------------------------------
    # Display
    # --------------------------------------------------------

    cv2.imshow(
        "SafeGuard AI - Posture Classification",
        output
    )


    # --------------------------------------------------------
    # Quit
    # --------------------------------------------------------

    if cv2.waitKey(1) & 0xFF == ord("q"):

        break


# ------------------------------------------------------------
# Cleanup
# ------------------------------------------------------------

camera.release()

cv2.destroyAllWindows()

print()
print("SafeGuard posture detection stopped.")