import cv2

camera = cv2.VideoCapture(2, cv2.CAP_MSMF)

print("Camera opened:", camera.isOpened())
print("Press Q to close.")

while True:
    ret, frame = camera.read()

    if not ret:
        print("ERROR: Frame lost")
        break

    cv2.imshow("POCO Phone - SafeGuard Camera", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

camera.release()
cv2.destroyAllWindows()