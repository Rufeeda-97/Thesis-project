# Importing libraries
import cv2
import face_recognition as face_rec


# Function to resize an image
def resize(img, size):
    width = int(img.shape[1] * size)
    height = int(img.shape[0] * size)
    dimension = (width, height)

    return cv2.resize(
        img,
        dimension,
        interpolation=cv2.INTER_AREA
    )


# --------------------------------------------------
# Load Rufeeda's reference image
# --------------------------------------------------

rufeeda = face_rec.load_image_file("student_images/rufeeda.JPG")

rufeeda = cv2.cvtColor(
    rufeeda,
    cv2.COLOR_RGB2BGR
)

rufeeda = resize(rufeeda, 0.50)


# --------------------------------------------------
# Load test image
# --------------------------------------------------

rufeeda_test = face_rec.load_image_file(
    "student_images/elon musk.jpg"
)

rufeeda_test = cv2.cvtColor(
    rufeeda_test,
    cv2.COLOR_RGB2BGR
)

rufeeda_test = resize(rufeeda_test, 0.50)


# --------------------------------------------------
# Find Rufeeda's face
# --------------------------------------------------

rufeeda_rgb = cv2.cvtColor(
    rufeeda,
    cv2.COLOR_BGR2RGB
)

faceLocation_rufeeda = face_rec.face_locations(
    rufeeda_rgb
)[0]

encode_rufeeda = face_rec.face_encodings(
    rufeeda_rgb
)[0]

cv2.rectangle(
    rufeeda,
    (faceLocation_rufeeda[3], faceLocation_rufeeda[0]),
    (faceLocation_rufeeda[1], faceLocation_rufeeda[2]),
    (255, 0, 255),
    3
)


# --------------------------------------------------
# Find face in test image
# --------------------------------------------------

rufeeda_test_rgb = cv2.cvtColor(
    rufeeda_test,
    cv2.COLOR_BGR2RGB
)

faceLocation_rufeeda_test = face_rec.face_locations(
    rufeeda_test_rgb
)[0]

encode_rufeeda_test = face_rec.face_encodings(
    rufeeda_test_rgb
)[0]

cv2.rectangle(
    rufeeda_test,
    (
        faceLocation_rufeeda_test[3],
        faceLocation_rufeeda_test[0]
    ),
    (
        faceLocation_rufeeda_test[1],
        faceLocation_rufeeda_test[2]
    ),
    (255, 0, 255),
    3
)


# --------------------------------------------------
# Compare the two faces
# --------------------------------------------------

results = face_rec.compare_faces(
    [encode_rufeeda],
    encode_rufeeda_test
)

print(results)


# Show result on test image
cv2.putText(
    rufeeda_test,
    f"{results}",
    (50, 50),
    cv2.FONT_HERSHEY_COMPLEX,
    1,
    (0, 0, 255),
    2
)


# --------------------------------------------------
# Display images
# --------------------------------------------------

cv2.imshow("Rufeeda - Reference Image", rufeeda)
cv2.imshow("Test Image", rufeeda_test)

cv2.waitKey(0)
cv2.destroyAllWindows()