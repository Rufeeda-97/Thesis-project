import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from attendance_analytics import calculate_attendance
from pathlib import Path
from datetime import date
import subprocess
import sys

BASE_DIR = Path(__file__).resolve().parent

# Colour palette

BACKGROUND = "#F4F6F8"
NAVY = "#132D40"
WHITE = "#FFFFFF"
GREEN = "#176232"
RED = "#AD2433"
GREY = "#536777"

last_report = None


# Launch registration and camera programs

def launch_program(filename):
    subprocess.Popen(
        [sys.executable, str(BASE_DIR / filename)],
        cwd=BASE_DIR
    )


# Reset dashboard

def reset_report(*args):

    global last_report

    last_report = None

    for item in table.get_children():
        table.delete(item)

    for label in kpi_labels.values():
        label.config(text="--")

    export_button.config(state="disabled")

    status_label.config(
        text="Click Calculate Exam Eligibility to generate a report."
    )


# Change data source

def change_mode():

    if mode_var.get() == "demo":

        start_var.set("2026-06-01")
        end_var.set("2027-03-31")

        source_label.config(
            text="Synthetic data | Simulated academic year"
        )

    else:

        today = date.today()
        year = today.year if today.month >= 6 else today.year - 1

        start_var.set(f"{year}-06-01")
        end_var.set(today.isoformat())

        source_label.config(
            text="Live attendance records | Actual school calendar"
        )

    reset_report()


# Calculate attendance

def show_report():

    global last_report

    reset_report()

    try:

        report = calculate_attendance(
            report_date=end_var.get(),
            mode=mode_var.get(),
            start_date=start_var.get()
        )

        if report.empty:
            raise ValueError("No registered students found.")

    except Exception as error:

        messagebox.showerror("Error", str(error))
        return

    last_report = report.copy()

    last_report["start_date"] = start_var.get()
    last_report["report_date"] = end_var.get()
    last_report["data_source"] = mode_var.get()

    # Class-level KPIs

    total = len(report)

    average = report["attendance_percentage"].mean()

    eligible = (report["exam_status"] == "Eligible").sum()

    not_eligible = total - eligible

    kpi_labels["students"].config(text=total)
    kpi_labels["average"].config(text=f"{average:.2f}%")
    kpi_labels["eligible"].config(text=eligible)
    kpi_labels["not_eligible"].config(text=not_eligible)

    # Student-level results

    for _, student in report.iterrows():

        status = student["exam_status"]

        tag = "green" if status == "Eligible" else "red"

        table.insert(
            "", "end",
            values=(
                student["roll_number"],
                student["name"],
                student["total_days"],
                student["present_days"],
                student["absent_days"],
                f'{student["attendance_percentage"]:.2f}%',
                status
            ),
            tags=(tag,)
        )

    status_label.config(
        text=f"Report generated for {total} students | "
             f"{start_var.get()} to {end_var.get()} | "
             f"Source: {mode_var.get()}"
    )

    export_button.config(state="normal")


# Export report

def export_report():

    if last_report is None:
        return

    file_path = filedialog.asksaveasfilename(
        defaultextension=".csv",
        filetypes=[("CSV file", "*.csv")],
        initialfile="annual_attendance_report.csv"
    )

    if file_path:

        if Path(file_path).name.lower() in {
            "students.csv", "attendance.csv", "school_days.csv"
        }:
            messagebox.showwarning(
                "Invalid filename",
                "Please do not overwrite source datasets."
            )
            return

        columns = [
            "roll_number",
            "name",
            "data_source",
            "start_date",
            "report_date",
            "total_days",
            "present_days",
            "absent_days",
            "attendance_percentage",
            "exam_status"
        ]

        try:

            last_report[columns].to_csv(
                file_path,
                index=False
            )

            messagebox.showinfo(
                "Success",
                "Attendance report exported successfully."
            )

        except OSError as error:

            messagebox.showerror("Export failed", str(error))


# ===========================
# APPLICATION WINDOW
# ===========================

root = tk.Tk()

root.title("Smart Attendance | Teacher Dashboard")
root.geometry("1050x700")
root.minsize(900, 600)
root.configure(bg=BACKGROUND)


# Header

header = tk.Frame(root, bg=NAVY, padx=25, pady=20)
header.pack(fill="x")

tk.Label(
    header,
    text="Smart Attendance",
    font=("Arial", 25, "bold"),
    bg=NAVY,
    fg=WHITE
).pack(anchor="w")

tk.Label(
    header,
    text="Teacher Dashboard / Exam Eligibility Analytics",
    font=("Arial", 12),
    bg=NAVY,
    fg="#CDE3EE"
).pack(anchor="w", pady=5)


# Main content

body = tk.Frame(root, bg=BACKGROUND, padx=20, pady=15)
body.pack(fill="both", expand=True)


# Application buttons

actions = tk.Frame(body, bg=BACKGROUND)
actions.pack(fill="x", pady=(0, 15))

ttk.Button(
    actions,
    text="Register Student",
    command=lambda: launch_program("student_registration.py")
).pack(side="left", padx=(0, 10))

ttk.Button(
    actions,
    text="Start Camera Attendance",
    command=lambda: launch_program(
        "smart_attendence_system_program.py"
    )
).pack(side="left")


# Report settings

settings = tk.LabelFrame(
    body,
    text="Report Settings",
    bg=WHITE,
    fg=NAVY,
    padx=15,
    pady=12
)

settings.pack(fill="x", pady=(0, 15))

mode_var = tk.StringVar(value="demo")
start_var = tk.StringVar(value="2026-06-01")
end_var = tk.StringVar(value="2027-03-31")

tk.Radiobutton(
    settings,
    text="Demo Class",
    variable=mode_var,
    value="demo",
    bg=WHITE,
    command=change_mode
).grid(row=0, column=0, sticky="w")

tk.Radiobutton(
    settings,
    text="Live Class",
    variable=mode_var,
    value="live",
    bg=WHITE,
    command=change_mode
).grid(row=0, column=1, sticky="w")


# Date fields

tk.Label(
    settings,
    text="Academic Year Start",
    bg=WHITE
).grid(row=1, column=0, sticky="w", pady=5)

tk.Label(
    settings,
    text="Report Date",
    bg=WHITE
).grid(row=1, column=1, sticky="w", pady=5)

ttk.Entry(
    settings,
    textvariable=start_var,
    width=20
).grid(row=2, column=0, padx=(0, 12))

ttk.Entry(
    settings,
    textvariable=end_var,
    width=20
).grid(row=2, column=1, padx=(0, 12))


# Report buttons

ttk.Button(
    settings,
    text="Calculate Exam Eligibility",
    command=show_report
).grid(row=2, column=2, sticky="ew", padx=5)

export_button = ttk.Button(
    settings,
    text="Export CSV",
    command=export_report,
    state="disabled"
)

export_button.grid(row=2, column=3, padx=5)

settings.columnconfigure(2, weight=1)

source_label = tk.Label(
    settings,
    text="Synthetic data | Simulated academic year",
    bg=WHITE,
    fg=GREY
)

source_label.grid(
    row=3,
    column=0,
    columnspan=4,
    sticky="w",
    pady=(10, 0)
)


# KPI cards

kpi_frame = tk.Frame(body, bg=BACKGROUND)
kpi_frame.pack(fill="x", pady=(0, 15))

kpi_labels = {}


def create_kpi(column, key, title, color):

    kpi_frame.columnconfigure(column, weight=1)

    card = tk.Frame(
        kpi_frame,
        bg=WHITE,
        padx=15,
        pady=15,
        highlightbackground="#DCE4E8",
        highlightthickness=1
    )

    card.grid(
        row=0,
        column=column,
        sticky="nsew",
        padx=5
    )

    tk.Label(
        card,
        text=title,
        bg=WHITE,
        fg=GREY,
        font=("Arial", 12)
    ).pack(anchor="w")

    value = tk.Label(
        card,
        text="--",
        bg=WHITE,
        fg=color,
        font=("Arial", 25, "bold")
    )

    value.pack(anchor="w", pady=5)

    kpi_labels[key] = value


create_kpi(0, "students", "Total Students", NAVY)
create_kpi(1, "average", "Class Average", NAVY)
create_kpi(2, "eligible", "Eligible", GREEN)
create_kpi(3, "not_eligible", "Below Threshold", RED)


# Results section

results_header = tk.Frame(body, bg=BACKGROUND)
results_header.pack(fill="x")

tk.Label(
    results_header,
    text="Student Results",
    font=("Arial", 18, "bold"),
    fg=NAVY,
    bg=BACKGROUND
).pack(side="left")

tk.Label(
    results_header,
    text="Exam eligibility threshold: 75%",
    fg=GREY,
    bg=BACKGROUND
).pack(side="right")


# Student results table

style = ttk.Style(root)

style.configure(
    "Treeview",
    rowheight=32,
    font=("Arial", 11)
)

style.configure(
    "Treeview.Heading",
    font=("Arial", 11, "bold")
)

table_frame = tk.Frame(body, bg=WHITE)
table_frame.pack(fill="both", expand=True, pady=10)

columns = (
    "Roll No.",
    "Student",
    "Total Days",
    "Present",
    "Absent",
    "Attendance",
    "Exam Status"
)

table = ttk.Treeview(
    table_frame,
    columns=columns,
    show="headings",
    selectmode="none"
)

widths = [85, 155, 95, 85, 85, 110, 150]

for column, width in zip(columns, widths):

    table.heading(column, text=column)
    table.column(column, width=width, anchor="center")

table.tag_configure(
    "green",
    background="#E7F5E9",
    foreground=GREEN
)

table.tag_configure(
    "red",
    background="#FDEBEC",
    foreground=RED
)

table.pack(side="left", fill="both", expand=True)

scrollbar = ttk.Scrollbar(
    table_frame,
    orient="vertical",
    command=table.yview
)

scrollbar.pack(side="right", fill="y")

table.configure(yscrollcommand=scrollbar.set)


# Status information

status_label = tk.Label(
    body,
    text="Click Calculate Exam Eligibility to generate a report.",
    bg=BACKGROUND,
    fg=GREY,
    anchor="w"
)

status_label.pack(fill="x")


# Reset outdated results when report dates change

start_var.trace_add("write", reset_report)
end_var.trace_add("write", reset_report)

root.mainloop()