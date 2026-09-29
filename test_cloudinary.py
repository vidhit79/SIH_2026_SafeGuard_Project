from cloud.evidence_uploader import upload_photo


photo_path = r"C:\Safe Guard AI\evidence\accident_20260828_224527.jpg"


print("=" * 60)
print("SAFEGUARD AI - CLOUDINARY PHOTO TEST")
print("=" * 60)


url = upload_photo(
    photo_path
)


print()
print("=" * 60)


if url:

    print("UPLOAD SUCCESS")
    print()
    print("PHOTO URL:")
    print(url)

else:

    print("UPLOAD FAILED")


print("=" * 60)