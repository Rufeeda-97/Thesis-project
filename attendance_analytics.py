import pandas as pd
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

def calculate_attendance(
    report_date="2027-03-31",
    mode="demo",
    start_date="2026-06-01"
):
    if mode == "demo":
        data_dir = BASE_DIR / "demo_data"
    else:
        data_dir = BASE_DIR
    # Extract data

    students = pd.read_csv(
        BASE_DIR / "students.csv",
        dtype={"roll_number": str}
    )

    attendance = pd.read_csv(
        data_dir / "attendance.csv",
        dtype={"roll_number": str}
    )

    school_days = pd.read_csv(
        data_dir / "school_days.csv"
    )

    # Explore data

    print("Student dataset:", students.shape)
    print("Attendance dataset:", attendance.shape)
    print("School calendar:", school_days.shape)

    print("\nAttendance sample:")
    print(attendance.head())

    '''clean data'''
    # Convert dates into datetime format

    attendance["date"] = pd.to_datetime(
        attendance["date"], errors="coerce"
    )

    school_days["date"] = pd.to_datetime(
        school_days["date"], errors="coerce"
    )

    # Clean the school calendar

    school_days = school_days.dropna(subset=["date"])
    school_days = school_days.drop_duplicates(subset=["date"])

    # Filter calendar according to the report date

    start = pd.to_datetime(start_date, format="%Y-%m-%d")
    end = pd.to_datetime(report_date, format="%Y-%m-%d")

    if start > end:
        raise ValueError("Start date cannot be after report date.")

    if mode == "live" and end.date() > pd.Timestamp.today().date():
        raise ValueError("Live report date cannot be in the future.")

    school_days = school_days[
        (school_days["date"] >= start) &
        (school_days["date"] <= end)
        ]

    if school_days.empty:
        raise ValueError("No teaching days in the selected period.")

    
    # Clean attendance records

    attendance_clean = attendance.dropna(
        subset=["roll_number", "date"]
    )

    attendance_clean = attendance_clean.drop_duplicates(
        subset=["roll_number", "date"]
    )

    # Keep only registered students

    attendance_clean = attendance_clean[
        attendance_clean["roll_number"].isin(students["roll_number"])
    ]

    # Keep only valid teaching days

    attendance_clean = attendance_clean[
        attendance_clean["date"].isin(school_days["date"])
    ]

    # Check the results

    print("\nData cleaning results:")
    print("Original records:", len(attendance))
    print("Cleaned records:", len(attendance_clean))
    print("Removed records:", len(attendance) - len(attendance_clean))

    '''count no of days attended by students'''

    # Count attendance days for each student

    attendance_summary = attendance_clean.groupby(
        "roll_number"
    )["date"].nunique().reset_index()

    attendance_summary.columns = ["roll_number", "present_days"]

    print("\nAttendance summary:")
    print(attendance_summary)

    '''merge with student info'''

    # Combine student information with attendance summary

    report = students.merge(
        attendance_summary,
        on="roll_number",
        how="left"
    )

    report["present_days"] = report["present_days"].fillna(0).astype(int)

    '''calculate kpis'''

    # Calculate attendance statistics

    report["total_days"] = len(school_days)

    report["absent_days"] = (
        report["total_days"] - report["present_days"]
    )

    report["attendance_percentage"] = (
        report["present_days"] / report["total_days"] * 100
    )

    print("\nAnnual attendance report:")

    print(report[[
        "name",
        "total_days",
        "present_days",
        "absent_days",
        "attendance_percentage"
    ]])

    # Define the eligibility function

    def check_eligibility(percentage):
        if percentage >= 75:
            return "Eligible"
        else:
            return "Not eligible"


    # Apply the business rule to each student

    report["exam_status"] = report["attendance_percentage"].apply(
        check_eligibility
    )

    print("\nExam eligibility report:")

    print(report[[
        "name",
        "attendance_percentage",
        "exam_status"
    ]])

    '''calculate class level kpis'''

    class_average = report["attendance_percentage"].mean()

    eligible_students = (report["exam_status"] == "Eligible").sum()

    not_eligible_students = (report["exam_status"] == "Not eligible").sum()

    print("\nClass summary:")
    print(f"Average attendance: {class_average:.2f}%")
    print("Eligible students:", eligible_students)
    print("Not eligible students:", not_eligible_students)

    return report

if __name__ == "__main__":
    calculate_attendance()