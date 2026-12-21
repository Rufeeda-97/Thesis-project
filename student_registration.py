import csv
import shutil
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from PIL import Image, ImageOps, ImageTk


# Save files beside this Python script.
BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR / "student_images"
CSV_FILE = BASE_DIR / "students.csv"

IMAGE_DIR.mkdir(exist_ok=True)


class StudentRegistration:
    def __init__(self, root):
        self.root = root
        self.root.title("Student Registration")
        self.root.geometry("440x640")

        self.selected_image = None
        self.preview_image = None

        tk.Label(
            root,
            text="Register a Student",
            font=("Arial", 20, "bold")
        ).pack(pady=20)

        tk.Label(root, text="First Name").pack()
        self.first_name_entry = tk.Entry(root, width=35)
        self.first_name_entry.pack(pady=(5, 15))

        tk.Label(root, text="Last Name").pack()
        self.last_name_entry = tk.Entry(root, width=35)
        self.last_name_entry.pack(pady=(5, 15))

        tk.Label(root, text="Roll Number").pack()
        self.roll_entry = tk.Entry(root, width=35)
        self.roll_entry.pack(pady=(5, 15))

        tk.Button(
            root,
            text="Upload Student Image",
            command=self.upload_image
        ).pack(pady=10)

        self.image_label = tk.Label(
            root,
            text="No image selected"
        )
        self.image_label.pack(pady=10)

        tk.Button(
            root,
            text="Save Student",
            command=self.save_student,
            bg="#237a45",
            fg="black",
            font=("Arial", 12, "bold"),
            width=20
        ).pack(pady=20)

    def upload_image(self):
        file_path = filedialog.askopenfilename(
            title="Select Student Photograph",
            filetypes=[
                ("Image files", "*.jpg *.jpeg *.png"),
                ("All files", "*.*")
            ]
        )

        if not file_path:
            return

        try:
            with Image.open(file_path) as image:
                if image.format not in {"JPEG", "PNG"}:
                    raise ValueError("Please select a JPG or PNG image.")

                preview = ImageOps.exif_transpose(image).convert("RGB")
                preview.thumbnail((180, 180))

            self.preview_image = ImageTk.PhotoImage(preview)
            self.image_label.config(
                image=self.preview_image,
                text=""
            )
            self.selected_image = Path(file_path)

        except Exception as error:
            messagebox.showerror(
                "Invalid Image",
                f"Could not open this image:\n{error}"
            )

    def save_student(self):
        first_name = self.first_name_entry.get().strip()
        last_name = self.last_name_entry.get().strip()
        roll_number = self.roll_entry.get().strip()

        if not first_name or not last_name or not roll_number:
            messagebox.showwarning(
                "Missing Information",
                "Please enter the student's first name, last name, and roll number."
            )
            return

        name = f"{first_name} {last_name}"
        # Restrict characters because the roll number becomes a filename.
        if not all(
            character.isalnum() or character in "-_"
            for character in roll_number
        ):
            messagebox.showwarning(
                "Invalid Roll Number",
                "Use only letters, numbers, hyphens, or underscores."
            )
            return

        if self.selected_image is None:
            messagebox.showwarning(
                "Missing Image",
                "Please upload a student photograph."
            )
            return

        try:
            # Prevent two students from sharing the same roll number.
            if CSV_FILE.exists() and CSV_FILE.stat().st_size > 0:
                with CSV_FILE.open(
                    "r", newline="", encoding="utf-8"
                ) as file:
                    for student in csv.DictReader(file):
                        if student["roll_number"].casefold() == roll_number.casefold():
                            messagebox.showerror(
                                "Duplicate Roll Number",
                                "This roll number is already registered."
                            )
                            return

            extension = self.selected_image.suffix.lower()
            destination = IMAGE_DIR / f"{roll_number}{extension}"

            if self.selected_image.resolve() != destination.resolve():
                shutil.copy2(self.selected_image, destination)

            needs_header = (
                not CSV_FILE.exists()
                or CSV_FILE.stat().st_size == 0
            )

            with CSV_FILE.open(
                "a", newline="", encoding="utf-8"
            ) as file:
                writer = csv.DictWriter(
                    file,
                    fieldnames=["name", "roll_number", "image_path"]
                )

                if needs_header:
                    writer.writeheader()

                writer.writerow({
                    "name": name,
                    "roll_number": roll_number,
                    "image_path": destination.relative_to(BASE_DIR).as_posix()
                })

            messagebox.showinfo(
                "Registration Successful",
                f"{name} has been registered."
            )

            self.first_name_entry.delete(0, tk.END)
            self.last_name_entry.delete(0, tk.END)
            self.roll_entry.delete(0, tk.END)
            self.selected_image = None
            self.preview_image = None
            self.image_label.config(image="", text="No image selected")

        except Exception as error:
            messagebox.showerror(
                "Save Failed",
                f"Could not save the student:\n{error}"
            )


if __name__ == "__main__":
    root = tk.Tk()
    app = StudentRegistration(root)
    root.mainloop()