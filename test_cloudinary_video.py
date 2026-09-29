from cloud.evidence_uploader import upload_video


video_path = r"C:\Safe Guard AI\evidence\accident_20260828_224527.mp4"


print("=" * 60)
print("SAFEGUARD AI - CLOUDINARY VIDEO TEST")
print("=" * 60)


url = upload_video(
    video_path
)


print()
print("=" * 60)


if url:

    print("VIDEO UPLOAD SUCCESS")
    print()
    print("VIDEO URL:")
    print(url)

else:

    print("VIDEO UPLOAD FAILED")


print("=" * 60)