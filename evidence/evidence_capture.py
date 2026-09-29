import cv2
import os
import time
from datetime import datetime


# ============================================================
# SAFEGUARD AI
# PHASE 8A - EVIDENCE CAPTURE
# ============================================================


# ------------------------------------------------------------
# PROJECT PATH
# ------------------------------------------------------------

PROJECT_ROOT = os.path.dirname(
    os.path.dirname(
        os.path.abspath(__file__)
    )
)

EVIDENCE_FOLDER = os.path.join(
    PROJECT_ROOT,
    "data",
    "evidence"
)


# Create evidence directory automatically
os.makedirs(
    EVIDENCE_FOLDER,
    exist_ok=True
)


# ============================================================
# EVIDENCE CAPTURE CLASS
# ============================================================

class EvidenceCapture:

    def __init__(self):

        self.video_writer = None
        self.recording = False
        self.recording_end_time = 0

        print("Evidence system: ONLINE")


    # ========================================================
    # TIMESTAMP
    # ========================================================

    def timestamp(self):

        return datetime.now().strftime(
            "%Y%m%d_%H%M%S"
        )


    # ========================================================
    # CAPTURE PHOTO
    # ========================================================

    def capture_photo(self, frame):

        if frame is None:

            print("ERROR: Invalid frame.")
            return None


        filename = (
            "accident_"
            + self.timestamp()
            + ".jpg"
        )


        filepath = os.path.join(
            EVIDENCE_FOLDER,
            filename
        )


        success = cv2.imwrite(
            filepath,
            frame
        )


        if success:

            print()
            print("📸 EVIDENCE PHOTO SAVED")
            print(filepath)

            return filepath

        else:

            print(
                "ERROR: Could not save photo."
            )

            return None


    # ========================================================
    # START VIDEO RECORDING
    # ========================================================

    def start_video(
        self,
        frame,
        fps=20,
        duration=10
    ):

        if self.recording:

            return


        timestamp = self.timestamp()


        filename = (
            "accident_"
            + timestamp
            + ".mp4"
        )


        filepath = os.path.join(
            EVIDENCE_FOLDER,
            filename
        )


        height, width = frame.shape[:2]


        fourcc = cv2.VideoWriter_fourcc(
            *"mp4v"
        )


        self.video_writer = cv2.VideoWriter(

            filepath,

            fourcc,

            fps,

            (width, height)

        )


        if not self.video_writer.isOpened():

            print(
                "ERROR: Could not start video writer."
            )

            self.video_writer = None

            return


        self.recording = True


        self.recording_end_time = (
            time.time()
            + duration
        )


        self.video_path = filepath


        print()
        print("🎥 EVIDENCE VIDEO RECORDING")
        print(
            f"Duration: {duration} seconds"
        )


    # ========================================================
    # ADD FRAME TO VIDEO
    # ========================================================

    def write_frame(self, frame):

        if not self.recording:

            return


        if self.video_writer is not None:

            self.video_writer.write(
                frame
            )


        if time.time() >= self.recording_end_time:

            self.stop_video()


    # ========================================================
    # STOP VIDEO
    # ========================================================

    def stop_video(self):

        if not self.recording:

            return


        if self.video_writer is not None:

            self.video_writer.release()


        self.video_writer = None

        self.recording = False


        print()
        print("🎥 EVIDENCE VIDEO SAVED")
        print(self.video_path)


    # ========================================================
    # CLEANUP
    # ========================================================

    def cleanup(self):

        if self.recording:

            self.stop_video()