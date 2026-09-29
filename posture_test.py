import cv2
from ultralytics import YOLO

# Load YOLO pose model
model = YOLO("yolo11n-pose.pt")

# Open laptop camera
camera = cv2.VideoCapture(0)

if not camera.isOpened():
    print("ERROR: Camera could not be opened.")
    exit()

print("Pose detection started.")
print("Press Q to quit.")

while True:

    success, frame = camera.read()

    if not success:
        print("ERROR: Could not read camera frame.")
        break

    # Pose detection
    results = model(frame, conf=0.5)

    # Draw pose results
    output = results[0].plot()

    cv2.imshow(
        "SafeGuard - Phase 2 Pose Detection",
        output
    )

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()