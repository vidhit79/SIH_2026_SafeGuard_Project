import tkinter as tk
import cv2
import time
import math
from collections import deque
from PIL import Image, ImageTk
from ultralytics import YOLO


# ============================================================
# SAFEGUARD AI
# PHASE 8.3
# LIVE CAMERA + YOLO + POSTURE + MOVEMENT
# ============================================================


MODEL_PATH = "yolo11n-pose.pt"

CONFIDENCE = 0.5

MOVING_THRESHOLD = 8.0
LOW_MOVEMENT_THRESHOLD = 2.5

MOVEMENT_HISTORY_SIZE = 8


# ============================================================
# COLORS
# ============================================================

BLACK = "#000000"
DARK = "#050505"
PANEL = "#0A0A0A"
CAMERA_BG = "#030303"

WHITE = "#FFFFFF"
LIGHT = "#F2F2F2"
GREY = "#888888"
BORDER = "#252525"


# ============================================================
# WINDOW
# ============================================================

root = tk.Tk()

root.title("SafeGuard AI - Emergency Command Center")

root.configure(bg=BLACK)

root.attributes("-fullscreen", True)


# ============================================================
# LOAD YOLO
# ============================================================

print("=" * 65)
print("SAFEGUARD AI - POSTURE + MOVEMENT DASHBOARD")
print("=" * 65)

print("Loading YOLO Pose model...")

model = YOLO(MODEL_PATH)

print("YOLO Pose: ONLINE")


# ============================================================
# CAMERA
# ============================================================

camera = cv2.VideoCapture(0)

if not camera.isOpened():

    print("ERROR: Camera could not be opened.")

    root.destroy()
    exit()


camera.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

print("Camera: ONLINE")
print("Dashboard started.")
print("Press ESC to exit.")
print("=" * 65)


# ============================================================
# STATE VARIABLES
# ============================================================

previous_points = None

movement_history = deque(
    maxlen=MOVEMENT_HISTORY_SIZE
)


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


def safe_point(keypoints, index):

    x = float(keypoints[index][0])
    y = float(keypoints[index][1])

    return x, y


# ============================================================
# POSTURE CALCULATION
# ============================================================

def calculate_posture(person):

    # COCO keypoints
    # 0 nose
    # 5 left shoulder
    # 6 right shoulder
    # 11 left hip
    # 12 right hip
    # 13 left knee
    # 14 right knee
    # 15 left ankle
    # 16 right ankle


    shoulder_left = safe_point(person, 5)
    shoulder_right = safe_point(person, 6)

    hip_left = safe_point(person, 11)
    hip_right = safe_point(person, 12)

    knee_left = safe_point(person, 13)
    knee_right = safe_point(person, 14)

    ankle_left = safe_point(person, 15)
    ankle_right = safe_point(person, 16)


    shoulder = midpoint(
        shoulder_left,
        shoulder_right
    )

    hip = midpoint(
        hip_left,
        hip_right
    )

    knee = midpoint(
        knee_left,
        knee_right
    )

    ankle = midpoint(
        ankle_left,
        ankle_right
    )


    # --------------------------------------------------------
    # BODY GEOMETRY
    # --------------------------------------------------------

    torso_dx = abs(
        hip[0] - shoulder[0]
    )

    torso_dy = abs(
        hip[1] - shoulder[1]
    )


    torso_length = math.sqrt(
        torso_dx ** 2 +
        torso_dy ** 2
    )


    if torso_length < 10:

        return "UNKNOWN"


    # Angle from vertical.
    # 0 = vertical
    # 90 = horizontal

    torso_angle = math.degrees(
        math.atan2(
            torso_dx,
            torso_dy
        )
    )


    # --------------------------------------------------------
    # BODY BOUNDING BOX
    # --------------------------------------------------------

    points = [

        shoulder_left,
        shoulder_right,

        hip_left,
        hip_right,

        knee_left,
        knee_right,

        ankle_left,
        ankle_right

    ]


    valid_points = [

        p for p in points
        if p[0] > 0 and p[1] > 0

    ]


    if len(valid_points) < 5:

        return "UNKNOWN"


    min_x = min(
        p[0] for p in valid_points
    )

    max_x = max(
        p[0] for p in valid_points
    )

    min_y = min(
        p[1] for p in valid_points
    )

    max_y = max(
        p[1] for p in valid_points
    )


    width = max_x - min_x
    height = max_y - min_y


    if height < 10:

        return "UNKNOWN"


    aspect_ratio = width / height


    # --------------------------------------------------------
    # LEG EXTENSION
    # --------------------------------------------------------

    leg_length = distance(
        hip,
        ankle
    )


    torso_height = distance(
        shoulder,
        hip
    )


    # --------------------------------------------------------
    # LYING
    # --------------------------------------------------------

    if (

        torso_angle > 60
        and
        aspect_ratio > 1.15

    ):

        return "LYING"


    # --------------------------------------------------------
    # STANDING
    # --------------------------------------------------------

    if (

        torso_angle < 25
        and
        height > width * 1.25
        and
        leg_length > torso_height * 1.1

    ):

        return "STANDING"


    # --------------------------------------------------------
    # SITTING
    # --------------------------------------------------------

    if (

        torso_angle < 50
        and
        leg_length < torso_height * 1.6

    ):

        return "SITTING"


    # --------------------------------------------------------
    # FALLBACK
    # --------------------------------------------------------

    if torso_angle > 60:

        return "LYING"


    if height > width * 1.2:

        return "STANDING"


    return "SITTING"


# ============================================================
# MAIN HEADER
# ============================================================

header = tk.Frame(
    root,
    bg=BLACK
)

header.pack(
    fill="x",
    pady=8
)


tk.Label(
    header,
    text="SAFEGUARD AI",
    font=("Segoe UI", 26, "bold"),
    fg=WHITE,
    bg=BLACK
).pack()


tk.Label(
    header,
    text="AUTONOMOUS ACCIDENT RESPONSE SYSTEM",
    font=("Segoe UI", 9),
    fg=GREY,
    bg=BLACK
).pack()


# ============================================================
# MAIN AREA
# ============================================================

main = tk.Frame(
    root,
    bg=BLACK
)

main.pack(
    fill="both",
    expand=True,
    padx=25,
    pady=10
)


# ============================================================
# CAMERA PANEL
# ============================================================

camera_panel = tk.Frame(
    main,
    bg=PANEL,
    highlightbackground=BORDER,
    highlightthickness=1
)

camera_panel.pack(
    side="left",
    fill="both",
    expand=True,
    padx=(0, 8)
)


tk.Label(
    camera_panel,
    text="LIVE INCIDENT CAMERA",
    font=("Segoe UI", 15, "bold"),
    fg=WHITE,
    bg=PANEL
).pack(pady=7)


camera_display = tk.Label(
    camera_panel,
    bg=CAMERA_BG
)

camera_display.pack(
    fill="both",
    expand=True,
    padx=12,
    pady=8
)


camera_status = tk.Label(
    camera_panel,
    text="● CAMERA ONLINE",
    font=("Segoe UI", 10, "bold"),
    fg=WHITE,
    bg=PANEL
)

camera_status.pack(pady=7)


# ============================================================
# AI PANEL
# ============================================================

ai_panel = tk.Frame(
    main,
    bg=PANEL,
    width=370,
    highlightbackground=BORDER,
    highlightthickness=1
)

ai_panel.pack(
    side="right",
    fill="y",
    padx=(8, 0)
)

ai_panel.pack_propagate(False)


tk.Label(
    ai_panel,
    text="AI ANALYSIS",
    font=("Segoe UI", 15, "bold"),
    fg=WHITE,
    bg=PANEL
).pack(pady=12)


# ============================================================
# PERSON
# ============================================================

person_value = tk.Label(
    ai_panel,
    text="NOT DETECTED",
    font=("Segoe UI", 17, "bold"),
    fg=WHITE,
    bg=PANEL
)

person_value.pack(pady=5)


tk.Label(
    ai_panel,
    text="PERSON STATUS",
    font=("Segoe UI", 9),
    fg=GREY,
    bg=PANEL
).pack()


# ============================================================
# POSTURE
# ============================================================

posture_value = tk.Label(
    ai_panel,
    text="UNKNOWN",
    font=("Segoe UI", 24, "bold"),
    fg=WHITE,
    bg=PANEL
)

posture_value.pack(pady=12)


tk.Label(
    ai_panel,
    text="POSTURE",
    font=("Segoe UI", 9),
    fg=GREY,
    bg=PANEL
).pack()


# ============================================================
# MOVEMENT
# ============================================================

movement_value = tk.Label(
    ai_panel,
    text="NO PERSON",
    font=("Segoe UI", 20, "bold"),
    fg=WHITE,
    bg=PANEL
)

movement_value.pack(pady=12)


tk.Label(
    ai_panel,
    text="MOVEMENT",
    font=("Segoe UI", 9),
    fg=GREY,
    bg=PANEL
).pack()


# ============================================================
# MOTION
# ============================================================

motion_value = tk.Label(
    ai_panel,
    text="0.00 px",
    font=("Segoe UI", 16, "bold"),
    fg=WHITE,
    bg=PANEL
)

motion_value.pack(pady=10)


tk.Label(
    ai_panel,
    text="AVERAGE BODY MOTION",
    font=("Segoe UI", 9),
    fg=GREY,
    bg=PANEL
).pack()


# ============================================================
# CONFIDENCE
# ============================================================

confidence_value = tk.Label(
    ai_panel,
    text="--",
    font=("Segoe UI", 16, "bold"),
    fg=WHITE,
    bg=PANEL
)

confidence_value.pack(pady=10)


tk.Label(
    ai_panel,
    text="PERSON CONFIDENCE",
    font=("Segoe UI", 9),
    fg=GREY,
    bg=PANEL
).pack()


# ============================================================
# FPS
# ============================================================

fps_value = tk.Label(
    ai_panel,
    text="0 FPS",
    font=("Segoe UI", 14, "bold"),
    fg=WHITE,
    bg=PANEL
)

fps_value.pack(pady=10)


# ============================================================
# SEPARATOR
# ============================================================

tk.Frame(
    ai_panel,
    bg=BORDER,
    height=1
).pack(
    fill="x",
    padx=20,
    pady=10
)


# ============================================================
# SYSTEM STATUS
# ============================================================

tk.Label(
    ai_panel,
    text="SYSTEM STATUS",
    font=("Segoe UI", 10, "bold"),
    fg=WHITE,
    bg=PANEL
).pack(pady=4)


tk.Label(
    ai_panel,
    text="YOLO POSE       ONLINE",
    font=("Consolas", 9),
    fg=LIGHT,
    bg=PANEL
).pack(pady=2)


tk.Label(
    ai_panel,
    text="CAMERA          ONLINE",
    font=("Consolas", 9),
    fg=LIGHT,
    bg=PANEL
).pack(pady=2)


tk.Label(
    ai_panel,
    text="MOVEMENT        ACTIVE",
    font=("Consolas", 9),
    fg=LIGHT,
    bg=PANEL
).pack(pady=2)


# ============================================================
# FPS
# ============================================================

previous_time = time.time()


# ============================================================
# UPDATE
# ============================================================

def update_dashboard():

    global previous_points
    global previous_time


    success, frame = camera.read()


    if not success:

        camera_status.config(
            text="CAMERA ERROR"
        )

        root.after(
            30,
            update_dashboard
        )

        return


    frame = cv2.flip(
        frame,
        1
    )


    # ========================================================
    # YOLO
    # ========================================================

    results = model(
        frame,
        conf=CONFIDENCE,
        verbose=False
    )


    result = results[0]


    person_detected = False

    person_count = 0

    best_confidence = 0

    posture = "UNKNOWN"

    movement_status = "NO PERSON"

    average_movement = 0


    # ========================================================
    # FIND PERSON
    # ========================================================

    if (

        result.keypoints is not None
        and
        len(result.keypoints.xy) > 0

    ):

        # Use first detected person
        person = result.keypoints.xy[0]


        if len(person) >= 17:

            person_detected = True

            person_count = len(
                result.keypoints.xy
            )


            if result.boxes is not None:

                for box in result.boxes:

                    class_id = int(
                        box.cls[0]
                    )

                    if class_id == 0:

                        conf = float(
                            box.conf[0]
                        )

                        best_confidence = max(
                            best_confidence,
                            conf
                        )


            # =================================================
            # POSTURE
            # =================================================

            posture = calculate_posture(
                person
            )


            # =================================================
            # MOVEMENT
            # =================================================

            current_points = []


            indexes = [
                0,
                5,
                6,
                11,
                12,
                13,
                14,
                15,
                16
            ]


            for index in indexes:

                point = safe_point(
                    person,
                    index
                )

                current_points.append(
                    point
                )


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


                    if d < 100:

                        distances.append(d)


                if distances:

                    movement = (
                        sum(distances)
                        /
                        len(distances)
                    )

                else:

                    movement = 0


            else:

                movement = 0


            previous_points = current_points


            movement_history.append(
                movement
            )


            if movement_history:

                average_movement = (
                    sum(movement_history)
                    /
                    len(movement_history)
                )


            # =================================================
            # MOVEMENT CLASSIFICATION
            # =================================================

            if average_movement >= MOVING_THRESHOLD:

                movement_status = "MOVING"


            elif average_movement >= LOW_MOVEMENT_THRESHOLD:

                movement_status = "LOW MOVEMENT"


            else:

                movement_status = "NO MOVEMENT"


    else:

        previous_points = None

        movement_history.clear()


    # ========================================================
    # DRAW YOLO
    # ========================================================

    if person_detected:

        output = result.plot()

    else:

        output = frame.copy()


    # ========================================================
    # UPDATE PANEL
    # ========================================================

    if person_detected:

        person_value.config(
            text=f"DETECTED ({person_count})"
        )

        confidence_value.config(
            text=f"{best_confidence * 100:.1f}%"
        )

        posture_value.config(
            text=posture
        )

        movement_value.config(
            text=movement_status
        )

        motion_value.config(
            text=f"{average_movement:.2f} px"
        )

    else:

        person_value.config(
            text="NOT DETECTED"
        )

        confidence_value.config(
            text="--"
        )

        posture_value.config(
            text="UNKNOWN"
        )

        movement_value.config(
            text="NO PERSON"
        )

        motion_value.config(
            text="0.00 px"
        )


    # ========================================================
    # FPS
    # ========================================================

    current_time = time.time()

    fps = 1 / max(
        current_time - previous_time,
        0.001
    )

    previous_time = current_time


    fps_value.config(
        text=f"{fps:.1f} FPS"
    )


    # ========================================================
    # DISPLAY
    # ========================================================

    output = cv2.cvtColor(
        output,
        cv2.COLOR_BGR2RGB
    )


    display_width = camera_display.winfo_width()

    display_height = camera_display.winfo_height()


    if (

        display_width > 10
        and
        display_height > 10

    ):

        frame_height, frame_width = output.shape[:2]


        ratio = min(

            display_width / frame_width,
            display_height / frame_height

        )


        new_width = int(
            frame_width * ratio
        )

        new_height = int(
            frame_height * ratio
        )


        output = cv2.resize(
            output,
            (
                new_width,
                new_height
            )
        )


    image = Image.fromarray(
        output
    )


    photo = ImageTk.PhotoImage(
        image=image
    )


    camera_display.config(
        image=photo
    )


    camera_display.image = photo


    root.after(
        15,
        update_dashboard
    )


# ============================================================
# EXIT
# ============================================================

def close_program(event=None):

    camera.release()

    root.destroy()


root.bind(
    "<Escape>",
    close_program
)


# ============================================================
# START
# ============================================================

update_dashboard()

root.mainloop()