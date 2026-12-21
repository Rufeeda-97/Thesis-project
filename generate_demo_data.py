import random
import csv
from datetime import date, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

start_date = date(2026, 6, 1)
end_date = date(2027, 3, 31)

holidays = [
    (date(2026, 10, 19), date(2026, 10, 23)),
    (date(2026, 12, 21), date(2027, 1, 5)),
    (date(2027, 1, 26), date(2027, 1, 26))
]

school_days = []
current_date = start_date

while current_date <= end_date:

    is_weekday = current_date.weekday() < 5

    is_holiday = any(
        start <= current_date <= end
        for start, end in holidays
    )

    if is_weekday and not is_holiday:
        school_days.append(current_date)

    current_date += timedelta(days=1)

with open(BASE_DIR / "demo_data" / "school_days.csv",
          "w", newline="") as file:

    writer = csv.writer(file)
    writer.writerow(["date"])

    for day in school_days:
        writer.writerow([day])

print("Total teaching days:", len(school_days))

'''attendence data'''

# Read student information

with open(BASE_DIR / "students.csv", "r") as file:
    students = list(csv.DictReader(file))

# Define different attendance percentages for seven students

attendance_rates = [100, 77, 64, 51, 88, 77, 79]

if len(students) != len(attendance_rates):
    raise ValueError("Expected exactly seven students.")

random.seed(42)

attendance_records = []

# Generate attendance for each student

for student, rate in zip(students, attendance_rates):

    present_days = int(len(school_days) * rate / 100)

    attended_dates = random.sample(school_days, present_days)

    for day in attended_dates:

        time = f"08:{random.randint(0, 15):02d}:00"

        attendance_records.append([
            student["roll_number"],
            student["name"],
            day,
            time
        ])

# Sort attendance records by date and time

attendance_records.sort(key=lambda row: (row[2], row[3]))

# Save the generated attendance records

with open(BASE_DIR / "demo_data" / "attendance.csv",
          "w", newline="") as file:

    writer = csv.writer(file)
    writer.writerow(["roll_number", "name", "date", "time"])
    writer.writerows(attendance_records)

print("Students:", len(students))
print("Attendance records:", len(attendance_records))