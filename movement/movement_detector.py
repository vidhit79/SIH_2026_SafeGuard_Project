import cv2
import math
import time
from collections import deque
from ultralytics import YOLO


# ============================================================
# SAFEGUARD AI
# PHASE 3 - BODY MOVEMENT DETECTION
# ============================================================

MODEL_PATH = "yolo11n-pose.pt"

CONFIDENCE = 0.5

HISTORY_SIZE = 10

# Movement thresholds in pixels
NO_MOVEMENT_THRESHOLD = 2.5
LOW_MOVEMENT_THRESHOLD = 8.0


print("=" * 60)
print("       SAFEGUARD AI - BODY MOVEMENT")
print("=" * 60)

print("Loading pose model...")

model = YOLO(MODEL_PATH)

print("Pose model: ONLINE")


camera = cv2.VideoCapture(0)

if not camera.isOpened():

    print("ERROR: Camera could not be opened.")
    exit()


print("Camera: ONLINE")
print()
print("Move your body.")
print("Then remain completely still.")
print("Press Q to quit.")
print("=" * 60)


# ------------------------------------------------------------
# Previous keypoints
# ------------------------------------------------------------

previous_points = None

movement_history = deque(
    maxlen=HISTORY_SIZE
)


# ------------------------------------------------------------
# Calculate distance
# ------------------------------------------------------------

def distance(p1, p2):

    return math.sqrt(
        (p1[0] - p2[0]) ** 2 +
        (p1[1] - p2[1]) ** 2
    )


# ------------------------------------------------------------
# Main loop
# ------------------------------------------------------------

while True:

    success, frame = camera.read()

    if not success:

        print("ERROR: Camera frame unavailable.")
        break


    # --------------------------------------------------------
    # Pose detection
    # --------------------------------------------------------

    results = model(
        frame,
        conf=CONFIDENCE,
        verbose=False
    )


    output = results[0].plot()


    movement_score = 0

    movement_status = "NO PERSON"


    # --------------------------------------------------------
    # Person detected
    # --------------------------------------------------------

    if (
        results[0].keypoints is not None
        and len(results[0].keypoints.xy) > 0
    ):

        person = results[0].keypoints.xy[0]


        # Important body points
        indexes = [
            0,   # nose
            5,   # left shoulder
            6,   # right shoulder
            11,  # left hip
            12,  # right hip
            13,  # left knee
            14,  # right knee
            15,  # left ankle
            16   # right ankle
        ]


        current_points = []


        for index in indexes:

            x = float(person[index][0])
            y = float(person[index][1])

            current_points.append(
                (x, y)
            )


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

                distances.append(d)


            # Remove very large outliers
            valid_distances = [
                d for d in distances
                if d < 100
            ]


            if len(valid_distances) > 0:

                movement_score = sum(
                    valid_distances
                ) / len(valid_distances)


        previous_points = current_points


        # ----------------------------------------------------
        # Store movement
        # ----------------------------------------------------

        movement_history.append(
            movement_score
        )


        # ----------------------------------------------------
        # Average movement
        # ----------------------------------------------------

        if len(movement_history) > 0:

            average_movement = (
                sum(movement_history)
                /
                len(movement_history)
            )

        else:

            average_movement = 0


        # ----------------------------------------------------
        # Movement classification
        # ----------------------------------------------------

        if average_movement < NO_MOVEMENT_THRESHOLD:

            movement_status = "NO MOVEMENT"

        elif average_movement < LOW_MOVEMENT_THRESHOLD:

            movement_status = "LOW MOVEMENT"

        else:

            movement_status = "MOVING"


    # --------------------------------------------------------
    # Display panel
    # --------------------------------------------------------

    cv2.rectangle(
        output,
        (10, 10),
        (520, 160),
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
        f"MOVEMENT: {movement_status}",
        (20, 75),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (0, 255, 0),
        2
    )


    cv2.putText(
        output,
        f"SCORE: {movement_score:.2f}px",
        (20, 110),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )


    if len(movement_history) > 0:

        average_display = (
            sum(movement_history)
            /
            len(movement_history)
        )

    else:

        average_display = 0


    cv2.putText(
        output,
        f"AVERAGE: {average_display:.2f}px",
        (20, 140),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.65,
        (255, 255, 255),
        2
    )


    # --------------------------------------------------------
    # Show camera
    # --------------------------------------------------------

    cv2.imshow(
        "SafeGuard - Body Movement Detection",
        output
    )


    # --------------------------------------------------------
    # Quit
    # --------------------------------------------------------

    if cv2.waitKey(1) & 0xFF == ord("q"):

        break


camera.release()

cv2.destroyAllWindows()

print()
print("SafeGuard body movement detection stopped.")