import cv2
import time

from evidence_capture import EvidenceCapture


# ============================================================
# SAFEGUARD AI
# EVIDENCE CAPTURE TEST
# ============================================================

print("=" * 65)
print("       SAFEGUARD AI - EVIDENCE CAPTURE TEST")
print("=" * 65)


# ------------------------------------------------------------
# CAMERA
# ------------------------------------------------------------

camera = cv2.VideoCapture(0)


if not camera.isOpened():

    print("ERROR: Camera could not be opened.")
    exit()


print("Camera: ONLINE")


# ------------------------------------------------------------
# EVIDENCE SYSTEM
# ------------------------------------------------------------

evidence = EvidenceCapture()


print()
print("Press E to simulate emergency.")
print("Press Q to quit.")
print("=" * 65)


# ------------------------------------------------------------
# MAIN LOOP
# ------------------------------------------------------------

while True:

    success, frame = camera.read()


    if not success:

        print("ERROR: Camera frame unavailable.")
        break


    output = frame.copy()


    # --------------------------------------------------------
    # Recording
    # --------------------------------------------------------

    evidence.write_frame(
        output
    )


    # --------------------------------------------------------
    # Display status
    # --------------------------------------------------------

    if evidence.recording:

        cv2.putText(
            output,
            "🚨 RECORDING EVIDENCE",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 0, 255),
            2
        )

    else:

        cv2.putText(
            output,
            "SAFEGUARD - READY",
            (20, 40),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (0, 255, 0),
            2
        )


    cv2.putText(
        output,
        "E = Simulate Emergency",
        (20, 75),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2
    )


    cv2.putText(
        output,
        "Q = Quit",
        (20, 105),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.6,
        (255, 255, 255),
        2
    )


    cv2.imshow(
        "SafeGuard AI - Evidence Test",
        output
    )


    # --------------------------------------------------------
    # Keyboard
    # --------------------------------------------------------

    key = cv2.waitKey(1) & 0xFF


    # Emergency simulation

    if key == ord("e"):

        print()
        print("=" * 65)
        print("🚨 EMERGENCY SIMULATION")
        print("=" * 65)


        # Capture photo

        evidence.capture_photo(
            output
        )


        # Start 10-second video

        evidence.start_video(
            output,
            fps=20,
            duration=10
        )


    # Quit

    elif key == ord("q"):

        break


# ------------------------------------------------------------
# Cleanup
# ------------------------------------------------------------

evidence.cleanup()

camera.release()

cv2.destroyAllWindows()


print()
print("=" * 65)
print("Evidence test stopped.")
print("=" * 65)