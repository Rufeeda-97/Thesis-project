import cv2
import numpy as np
import face_recognition as face_rec
import os
import pyttsx3 as textSpeech
from datetime import  datetime

import csv
import platform
from pathlib import Path



engine = textSpeech.init()

def resize(img, size) :
    width = int(img.shape[1]*size)
    height = int(img.shape[0] * size)
    dimension = (width, height)
    return cv2.resize(img, dimension, interpolation= cv2.INTER_AREA)


BASE_DIR = Path(__file__).resolve().parent
STUDENTS_FILE = BASE_DIR / "students.csv"
ATTENDANCE_FILE = BASE_DIR / "attendance.csv"

# ATTENDANCE_FIELDS = ["roll_number", "name", "date", "time"]

studentImg = []
studentDetails = []

with STUDENTS_FILE.open(
    "r", newline="", encoding="utf-8-sig"
) as file:
    reader = csv.DictReader(file)

    for row in reader:
        image_path = BASE_DIR / row["image_path"]

        image = cv2.imread(str(image_path))

        if image is None:
            print(f"Could not load image for {row['name']}")
            continue

        studentImg.append(image)

        studentDetails.append({
            "name": row["name"],
            "roll_number": row["roll_number"]
        })
# path = 'student_images'
# studentImg = []
# studentName = []
# myList = os.listdir(path)
# for cl in myList :
#     curimg = cv2.imread(f'{path}/{cl}')
#     studentImg.append(curimg)
#     studentName.append(os.path.splitext(cl)[0])

# def findEncoding(images) :
#     imgEncodings = []
#     for img in images :
#         img = resize(img, 0.50)
#         img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
#         encoding = face_rec.face_encodings(img)[0]
#         imgEncodings.append(encoding)
#     return imgEncodings


def findEncoding(images, details):
    imgEncodings = []
    validStudentDetails = []

    for img, student in zip(images, details):
        img = resize(img, 0.50)
        img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        encodings = face_rec.face_encodings(img)

        if len(encodings) != 1:
            print(
                f"Skipping {student['name']}: "
                "the image must contain exactly one detectable face."
            )
            continue

        imgEncodings.append(encodings[0])
        validStudentDetails.append(student)

    return imgEncodings, validStudentDetails

def MarkAttendence(roll_number, name):
    now = datetime.now()
    today = now.strftime("%Y-%m-%d")
    timestr = now.strftime("%H:%M:%S")

    recorded_students = set()

    # Read existing attendance, if the file exists.
    if ATTENDANCE_FILE.exists():
        with ATTENDANCE_FILE.open(
            "r", newline="", encoding="utf-8"
        ) as file:
            reader = csv.DictReader(file)

            for row in reader:
                recorded_students.add((
                    row["roll_number"],
                    row["date"]
                ))

    # Record each student only once per day.
    if (roll_number, today) in recorded_students:
        return

    needs_header = (
        not ATTENDANCE_FILE.exists()
        or ATTENDANCE_FILE.stat().st_size == 0
    )

    with ATTENDANCE_FILE.open(
        "a", newline="", encoding="utf-8"
    ) as file:
        writer = csv.writer(file)

        if needs_header:
            writer.writerow(["roll_number", "name", "date", "time"])

        writer.writerow([roll_number, name, today, timestr])

    statement = f"Welcome to class, {name}"
    print(statement)
    engine.say(statement)
    engine.runAndWait()

# def MarkAttendence(name):
#     with open('attendence.csv', 'r+') as f:
#         myDatalist =  f.readlines()
#         nameList = []
#         for line in myDatalist :
#             entry = line.split(',')
#             nameList.append(entry[0])
#
#         if name not in nameList:
#             now = datetime.now()
#             timestr = now.strftime('%H:%M')
#             f.writelines(f'\n{name}, {timestr}')
#             statement = str('welcome to class' + name)
#             engine.say(statement)
#             engine.runAndWait()




# EncodeList = findEncoding(studentImg)

EncodeList, studentDetails = findEncoding(
    studentImg,
    studentDetails
)

if not EncodeList:
    raise SystemExit(
        "No valid student faces were loaded. Check the registered images."
    )

vid = cv2.VideoCapture(0, cv2.CAP_AVFOUNDATION)

if not vid.isOpened():
    print("Camera could not be opened")

while True:
    success, frame = vid.read()

    if not success or frame is None:
        print("Could not read camera frame")
        continue

    Smaller_frames = cv2.resize(frame, (0, 0), None, 0.25, 0.25)
    rgb_small_frame = cv2.cvtColor(Smaller_frames, cv2.COLOR_BGR2RGB)

    facesInFrame = face_rec.face_locations(rgb_small_frame)
    encodeFacesInFrame = face_rec.face_encodings(
        rgb_small_frame,
        facesInFrame
    )

    for encodeFace, faceloc in zip(encodeFacesInFrame, facesInFrame):

        matches = face_rec.compare_faces(EncodeList, encodeFace)
        facedis = face_rec.face_distance(EncodeList, encodeFace)

        matchIndex = np.argmin(facedis)

        if matches[matchIndex]:
            student = studentDetails[matchIndex]

            name = student["name"]
            roll_number = student["roll_number"]

            y1, x2, y2, x1 = faceloc
            y1, x2, y2, x1 = (
                y1 * 4,
                x2 * 4,
                y2 * 4,
                x1 * 4
            )

            cv2.rectangle(
                frame,
                (x1, y1),
                (x2, y2),
                (0, 255, 0),
                3
            )

            cv2.rectangle(
                frame,
                (x1, y2 - 25),
                (x2, y2),
                (0, 255, 0),
                cv2.FILLED
            )

            cv2.putText(
                frame,
                name,
                (x1 + 6, y2 - 6),
                cv2.FONT_HERSHEY_COMPLEX,
                1,
                (255, 255, 255),
                2
            )

            MarkAttendence(roll_number, name)

    cv2.imshow("video", frame)

    if cv2.waitKey(1) & 0xFF == ord("q"):
        break

vid.release()
cv2.destroyAllWindows()
