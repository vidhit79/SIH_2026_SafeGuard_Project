import cv2
import time
from ultralytics import YOLO


# ============================================================
# SAFEGUARD AI - PHASE 1
# Camera + YOLO Detection
# ============================================================

print("=" * 50)
print("        SAFEGUARD AI SAFETY SYSTEM")
print("=" * 50)
print("Starting system...")
print()


# ------------------------------------------------------------
# 1. Load YOLO model
# ------------------------------------------------------------

print("[1/3] Loading YOLO model...")

model = YOLO("yolo11n.pt")

print("      YOLO: ONLINE")


# ------------------------------------------------------------
# 2. Open laptop camera
# ------------------------------------------------------------

print("[2/3] Starting camera...")

camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("ERROR: Camera could not be opened.")
    exit()

print("      Camera: ONLINE")


# ------------------------------------------------------------
# 3. Start monitoring
# ------------------------------------------------------------

print("[3/3] SafeGuard monitoring started.")
print()
print("Press Q to stop.")
print("=" * 50)


previous_time = time.time()


while True:

    # --------------------------------------------------------
    # Read camera frame
    # --------------------------------------------------------

    success, frame = camera.read()

    if not success:
        print("ERROR: Could not read camera frame.")
        break


    # --------------------------------------------------------
    # YOLO detection + tracking
    # --------------------------------------------------------

    results = model.track(
        frame,
        persist=True,
        conf=0.5,
        tracker="bytetrack.yaml"
    )


    output = frame.copy()

    person_count = 0


    # --------------------------------------------------------
    # Process detected objects
    # --------------------------------------------------------

    if results[0].boxes is not None:

        for box in results[0].boxes:

            # Bounding box
            x1, y1, x2, y2 = box.xyxy[0].tolist()

            x1 = int(x1)
            y1 = int(y1)
            x2 = int(x2)
            y2 = int(y2)


            # Center coordinates
            center_x = int((x1 + x2) / 2)
            center_y = int((y1 + y2) / 2)


            # Confidence
            confidence = float(box.conf[0])


            # Class
            class_id = int(box.cls[0])
            object_name = model.names[class_id]


            # Tracking ID
            if box.id is not None:
                tracking_id = int(box.id[0])
            else:
                tracking_id = -1


            # Count people
            if object_name == "person":
                person_count += 1


            # ------------------------------------------------
            # Draw bounding box
            # ------------------------------------------------

            cv2.rectangle(
                output,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                2
            )


            # Center point
            cv2.circle(
                output,
                (center_x, center_y),
                5,
                (0, 0, 255),
                -1
            )


            # Information
            label = (
                f"ID:{tracking_id} "
                f"{object_name} "
                f"{confidence:.2f}"
            )

            coordinates = f"({center_x},{center_y})"


            # Display label
            cv2.putText(
                output,
                label,
                (x1, y1 - 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 0),
                2
            )


            # Display coordinates
            cv2.putText(
                output,
                coordinates,
                (x1, y1 - 8),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (0, 255, 255),
                2
            )


    # --------------------------------------------------------
    # FPS calculation
    # --------------------------------------------------------

    current_time = time.time()

    fps = 1 / (current_time - previous_time)

    previous_time = current_time


    # --------------------------------------------------------
    # SafeGuard information panel
    # --------------------------------------------------------

    cv2.rectangle(
        output,
        (10, 55),
        (330, 165),
        (0, 0, 0),
        -1
    )


    cv2.putText(
        output,
        "SAFEGUARD AI",
        (20, 85),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.8,
        (0, 255, 255),
        2
    )


    cv2.putText(
        output,
        "SYSTEM: MONITORING",
        (20, 112),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (0, 255, 0),
        2
    )


    cv2.putText(
        output,
        f"PERSONS: {person_count}",
        (20, 138),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2
    )


    cv2.putText(
        output,
        f"FPS: {fps:.1f}",
        (20, 160),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2
    )


    # --------------------------------------------------------
    # Display
    # --------------------------------------------------------

    cv2.imshow(
        "SafeGuard AI - Emergency Monitoring",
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
print("SafeGuard stopped.")