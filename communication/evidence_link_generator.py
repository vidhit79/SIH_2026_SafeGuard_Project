
import os
from pathlib import Path

import cloudinary
import cloudinary.uploader
from dotenv import load_dotenv


# ============================================================
# SAFEGUARD AI
# AUTOMATIC EVIDENCE LINK GENERATOR
#
# Uploads:
#   Accident Photo
#   Accident Video
#
# Returns:
#   HTTPS Cloudinary URLs
# ============================================================


class SafeGuardEvidenceLinkGenerator:

    def __init__(self):

        print()
        print("=" * 70)
        print("       SAFEGUARD AI - EVIDENCE LINK GENERATOR")
        print("=" * 70)

        # ----------------------------------------------------
        # PROJECT ROOT
        # ----------------------------------------------------

        self.project_root = Path(
            os.path.dirname(
                os.path.dirname(
                    os.path.abspath(__file__)
                )
            )
        )

        print()
        print("Project root:")
        print(self.project_root)

        # ----------------------------------------------------
        # LOAD ENVIRONMENT VARIABLES
        # ----------------------------------------------------

        load_dotenv(
            self.project_root / ".env"
        )

        cloud_name = os.getenv(
            "CLOUDINARY_CLOUD_NAME"
        )

        api_key = os.getenv(
            "CLOUDINARY_API_KEY"
        )

        api_secret = os.getenv(
            "CLOUDINARY_API_SECRET"
        )

        # ----------------------------------------------------
        # CHECK CREDENTIALS
        # ----------------------------------------------------

        if not cloud_name:

            raise RuntimeError(
                "CLOUDINARY_CLOUD_NAME is not configured."
            )

        if not api_key:

            raise RuntimeError(
                "CLOUDINARY_API_KEY is not configured."
            )

        if not api_secret:

            raise RuntimeError(
                "CLOUDINARY_API_SECRET is not configured."
            )

        # ----------------------------------------------------
        # CONFIGURE CLOUDINARY
        # ----------------------------------------------------

        cloudinary.config(

            cloud_name=cloud_name,

            api_key=api_key,

            api_secret=api_secret,

            secure=True
        )

        print()
        print("✓ Cloudinary credentials loaded.")
        print("✓ Cloudinary configured.")
        print("Evidence system: ONLINE")


    # ========================================================
    # UPLOAD PHOTO
    # ========================================================

    def upload_photo(
        self,
        photo_path
    ):

        photo_path = Path(
            photo_path
        )

        print()
        print("=" * 70)
        print("UPLOADING ACCIDENT PHOTO")
        print("=" * 70)

        # ----------------------------------------------------
        # CHECK FILE
        # ----------------------------------------------------

        if not photo_path.exists():

            print()
            print("❌ Photo file not found:")
            print(photo_path)

            return {

                "status": "FAILED",

                "reason":
                    "PHOTO FILE NOT FOUND",

                "url": None
            }

        print()
        print("Local photo:")
        print(photo_path)

        # ----------------------------------------------------
        # CLOUDINARY UPLOAD
        # ----------------------------------------------------

        try:

            result = cloudinary.uploader.upload(

                str(photo_path),

                resource_type="image",

                folder="safeguard_ai/evidence/photos",

                use_filename=True,

                unique_filename=True,

                overwrite=False
            )

            secure_url = result.get(
                "secure_url"
            )

            public_id = result.get(
                "public_id"
            )

            print()
            print("✓ PHOTO UPLOAD SUCCESSFUL")

            print()
            print("Cloudinary public ID:")
            print(public_id)

            print()
            print("PHOTO URL:")
            print(secure_url)

            return {

                "status": "UPLOADED",

                "url": secure_url,

                "public_id": public_id,

                "resource_type": "image"
            }

        except Exception as error:

            print()
            print("❌ PHOTO UPLOAD FAILED")
            print(error)

            return {

                "status": "FAILED",

                "reason": str(error),

                "url": None
            }


    # ========================================================
    # UPLOAD VIDEO
    # ========================================================

    def upload_video(
        self,
        video_path
    ):

        video_path = Path(
            video_path
        )

        print()
        print("=" * 70)
        print("UPLOADING ACCIDENT VIDEO")
        print("=" * 70)

        # ----------------------------------------------------
        # CHECK FILE
        # ----------------------------------------------------

        if not video_path.exists():

            print()
            print("❌ Video file not found:")
            print(video_path)

            return {

                "status": "FAILED",

                "reason":
                    "VIDEO FILE NOT FOUND",

                "url": None
            }

        print()
        print("Local video:")
        print(video_path)

        # ----------------------------------------------------
        # CLOUDINARY VIDEO UPLOAD
        # ----------------------------------------------------

        try:

            file_size_mb = (
                video_path.stat().st_size
                / (1024 * 1024)
            )

            print()
            print(
                f"Video size: {file_size_mb:.2f} MB"
            )

            # ------------------------------------------------
            # NORMAL UPLOAD
            # ------------------------------------------------

            if file_size_mb <= 100:

                result = cloudinary.uploader.upload(

                    str(video_path),

                    resource_type="video",

                    folder="safeguard_ai/evidence/videos",

                    use_filename=True,

                    unique_filename=True,

                    overwrite=False
                )

            # ------------------------------------------------
            # LARGE VIDEO UPLOAD
            # ------------------------------------------------

            else:

                print()
                print(
                    "Large video detected."
                )

                print(
                    "Using large upload mode..."
                )

                result = cloudinary.uploader.upload_large(

                    str(video_path),

                    resource_type="video",

                    folder="safeguard_ai/evidence/videos",

                    use_filename=True,

                    unique_filename=True,

                    overwrite=False
                )

            secure_url = result.get(
                "secure_url"
            )

            public_id = result.get(
                "public_id"
            )

            print()
            print("✓ VIDEO UPLOAD SUCCESSFUL")

            print()
            print("Cloudinary public ID:")
            print(public_id)

            print()
            print("VIDEO URL:")
            print(secure_url)

            return {

                "status": "UPLOADED",

                "url": secure_url,

                "public_id": public_id,

                "resource_type": "video"
            }

        except Exception as error:

            print()
            print("❌ VIDEO UPLOAD FAILED")
            print(error)

            return {

                "status": "FAILED",

                "reason": str(error),

                "url": None
            }


    # ========================================================
    # UPLOAD COMPLETE EVIDENCE
    # ========================================================

    def upload_evidence(
        self,
        photo_path=None,
        video_path=None
    ):

        print()
        print("=" * 70)
        print("🚨 SAFEGUARD AI - UPLOADING EMERGENCY EVIDENCE")
        print("=" * 70)

        photo_result = None
        video_result = None

        # ----------------------------------------------------
        # PHOTO
        # ----------------------------------------------------

        if photo_path:

            photo_result = self.upload_photo(
                photo_path
            )

        # ----------------------------------------------------
        # VIDEO
        # ----------------------------------------------------

        if video_path:

            video_result = self.upload_video(
                video_path
            )

        # ----------------------------------------------------
        # FINAL STATUS
        # ----------------------------------------------------

        photo_url = None
        video_url = None

        if photo_result:

            photo_url = photo_result.get(
                "url"
            )

        if video_result:

            video_url = video_result.get(
                "url"
            )

        if photo_url or video_url:

            overall_status = "PARTIAL"

        else:

            overall_status = "FAILED"

        if photo_url and video_url:

            overall_status = "SUCCESS"

        # ----------------------------------------------------
        # RESULT
        # ----------------------------------------------------

        result = {

            "status":
                overall_status,

            "photo": {

                "local_path":
                    str(photo_path)
                    if photo_path
                    else None,

                "url":
                    photo_url
            },

            "video": {

                "local_path":
                    str(video_path)
                    if video_path
                    else None,

                "url":
                    video_url
            }
        }

        # ----------------------------------------------------
        # DISPLAY
        # ----------------------------------------------------

        print()
        print("=" * 70)
        print("EVIDENCE LINK GENERATION COMPLETE")
        print("=" * 70)

        print()
        print("Overall status:")
        print(overall_status)

        print()
        print("Photo URL:")
        print(photo_url)

        print()
        print("Video URL:")
        print(video_url)

        print("=" * 70)

        return result


# ============================================================
# DIRECT TEST
# ============================================================

if __name__ == "__main__":

    print()
    print("=" * 70)
    print("       SAFEGUARD AI - EVIDENCE UPLOAD TEST")
    print("=" * 70)

    try:

        evidence = (
            SafeGuardEvidenceLinkGenerator()
        )

        # ----------------------------------------------------
        # ENTER TEST FILES
        # ----------------------------------------------------

        photo_path = input(
            "\nEnter accident PHOTO path: "
        ).strip()

        video_path = input(
            "Enter accident VIDEO path: "
        ).strip()

        # ----------------------------------------------------
        # UPLOAD
        # ----------------------------------------------------

        result = evidence.upload_evidence(

            photo_path=photo_path,

            video_path=video_path
        )

        # ----------------------------------------------------
        # FINAL RESULT
        # ----------------------------------------------------

        print()
        print("=" * 70)
        print("FINAL EVIDENCE RESULT")
        print("=" * 70)

        print(result)

    except Exception as error:

        print()
        print("=" * 70)
        print("❌ EVIDENCE SYSTEM FAILED")
        print("=" * 70)

        print(error)
