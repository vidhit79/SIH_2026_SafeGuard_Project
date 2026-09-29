import os

import cloudinary
import cloudinary.uploader

from dotenv import load_dotenv


# ============================================================
# LOAD ENVIRONMENT VARIABLES
# ============================================================

load_dotenv()


CLOUDINARY_CLOUD_NAME = os.getenv(
    "CLOUDINARY_CLOUD_NAME"
)

CLOUDINARY_API_KEY = os.getenv(
    "CLOUDINARY_API_KEY"
)

CLOUDINARY_API_SECRET = os.getenv(
    "CLOUDINARY_API_SECRET"
)


# ============================================================
# CHECK CONFIGURATION
# ============================================================

if not CLOUDINARY_CLOUD_NAME:
    raise RuntimeError(
        "CLOUDINARY_CLOUD_NAME is missing from .env"
    )


if not CLOUDINARY_API_KEY:
    raise RuntimeError(
        "CLOUDINARY_API_KEY is missing from .env"
    )


if not CLOUDINARY_API_SECRET:
    raise RuntimeError(
        "CLOUDINARY_API_SECRET is missing from .env"
    )


# ============================================================
# CLOUDINARY CONFIGURATION
# ============================================================

cloudinary.config(
    cloud_name=CLOUDINARY_CLOUD_NAME,
    api_key=CLOUDINARY_API_KEY,
    api_secret=CLOUDINARY_API_SECRET,
    secure=True
)


# ============================================================
# UPLOAD PHOTO
# ============================================================

def upload_photo(photo_path):

    if not photo_path:

        print(
            "PHOTO UPLOAD SKIPPED: No photo path."
        )

        return None


    if not os.path.exists(photo_path):

        print(
            "PHOTO UPLOAD ERROR:"
        )

        print(
            "File does not exist:",
            photo_path
        )

        return None


    try:

        print()
        print(
            "Uploading accident photo..."
        )


        result = cloudinary.uploader.upload(

            photo_path,

            folder="safeguard/emergencies",

            resource_type="image"

        )


        secure_url = result.get(
            "secure_url"
        )


        print(
            "PHOTO UPLOAD SUCCESS"
        )

        print(
            secure_url
        )


        return secure_url


    except Exception as error:

        print(
            "PHOTO UPLOAD ERROR:"
        )

        print(error)

        return None


# ============================================================
# UPLOAD VIDEO
# ============================================================

def upload_video(video_path):

    if not video_path:

        print(
            "VIDEO UPLOAD SKIPPED: No video path."
        )

        return None


    if not os.path.exists(video_path):

        print(
            "VIDEO UPLOAD ERROR:"
        )

        print(
            "File does not exist:",
            video_path
        )

        return None


    try:

        print()
        print(
            "Uploading accident video..."
        )


        result = cloudinary.uploader.upload_large(

            video_path,

            folder="safeguard/emergencies",

            resource_type="video"

        )


        secure_url = result.get(
            "secure_url"
        )


        print(
            "VIDEO UPLOAD SUCCESS"
        )

        print(
            secure_url
        )


        return secure_url


    except Exception as error:

        print(
            "VIDEO UPLOAD ERROR:"
        )

        print(error)

        return None


# ============================================================
# UPLOAD REPORT
# ============================================================

def upload_report(report_path):

    if not report_path:

        print(
            "REPORT UPLOAD SKIPPED: No report path."
        )

        return None


    if not os.path.exists(report_path):

        print(
            "REPORT UPLOAD ERROR:"
        )

        print(
            "File does not exist:",
            report_path
        )

        return None


    try:

        print()
        print(
            "Uploading emergency report..."
        )


        result = cloudinary.uploader.upload(

            report_path,

            folder="safeguard/emergencies",

            resource_type="raw"

        )


        secure_url = result.get(
            "secure_url"
        )


        print(
            "REPORT UPLOAD SUCCESS"
        )

        print(
            secure_url
        )


        return secure_url


    except Exception as error:

        print(
            "REPORT UPLOAD ERROR:"
        )

        print(error)

        return None