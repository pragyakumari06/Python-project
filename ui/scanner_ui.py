import sys
import os
import time
import tkinter as tk
from PIL import Image, ImageTk
import cv2

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from scanner.webcam import WebcamHandler
from Db import DatabaseManager

class SmartCampusUI:
    def __init__(self, root):
        self.root = root
        self.root.title("Smart Campus Entry Management System")
        self.root.geometry("1200x700")
        self.root.configure(bg="#0f172a")

        # Database
        self.db = DatabaseManager()

        # Webcam
        self.cam = WebcamHandler()

        # Prevent duplicate scans
        self.last_scan = None
        self.last_scan_time = 0

        # ------------------------------
        # HEADER
        # ------------------------------
        header = tk.Frame(root, bg="#1e293b", height=80)
        header.pack(fill="x")

        title = tk.Label(
            header,
            text="SMART CAMPUS ENTRY MANAGEMENT SYSTEM",
            font=("Arial", 24, "bold"),
            bg="#1e293b",
            fg="white"
        )
        title.pack(pady=20)

        # ------------------------------
        # MAIN CONTAINER
        # ------------------------------
        main = tk.Frame(root, bg="#0f172a")
        main.pack(fill="both", expand=True, padx=20, pady=20)

        # ------------------------------
        # LEFT SIDE - CAMERA
        # ------------------------------
        left_frame = tk.Frame(main, bg="#111827", bd=2, relief="ridge")
        left_frame.pack(side="left", fill="both", expand=True, padx=(0, 10))

        cam_title = tk.Label(
            left_frame,
            text="Live Camera Feed",
            font=("Arial", 18, "bold"),
            bg="#111827",
            fg="white"
        )
        cam_title.pack(pady=10)

        self.video_label = tk.Label(left_frame, bg="black")
        self.video_label.pack(padx=10, pady=10, fill="both", expand=True)

        # ------------------------------
        # RIGHT SIDE - STUDENT INFO
        # ------------------------------
        right_frame = tk.Frame(main, bg="#111827", width=350, bd=2, relief="ridge")
        right_frame.pack(side="right", fill="y")

        info_title = tk.Label(
            right_frame,
            text="Student Verification",
            font=("Arial", 20, "bold"),
            bg="#111827",
            fg="white"
        )
        info_title.pack(pady=20)

        # Student info fields
        self.name_var = tk.StringVar(value="Waiting for scan...")
        self.roll_var = tk.StringVar(value="-")
        self.branch_var = tk.StringVar(value="-")
        self.year_var = tk.StringVar(value="-")

        self.create_info_card(right_frame, "Name", self.name_var)
        self.create_info_card(right_frame, "Roll Number", self.roll_var)
        self.create_info_card(right_frame, "Branch", self.branch_var)
        self.create_info_card(right_frame, "Year", self.year_var)

        # Status box
        self.status_label = tk.Label(
            right_frame,
            text="READY TO SCAN",
            font=("Arial", 22, "bold"),
            bg="#1e293b",
            fg="#38bdf8",
            width=20,
            height=3
        )
        self.status_label.pack(pady=30)

        # Time Label
        self.time_label = tk.Label(
            right_frame,
            text="",
            font=("Arial", 14),
            bg="#111827",
            fg="white"
        )
        self.time_label.pack(pady=10)

        # Footer
        footer = tk.Label(
            right_frame,
            text="Press Q in OpenCV window to exit",
            font=("Arial", 10),
            bg="#111827",
            fg="#94a3b8"
        )
        footer.pack(side="bottom", pady=20)

        # Start webcam
        self.cam.start()

        # Start update loop
        self.update_frame()

    # --------------------------------------------------
    # CREATE INFO CARD
    # --------------------------------------------------
    def create_info_card(self, parent, title, variable):
        card = tk.Frame(parent, bg="#1e293b", padx=10, pady=10)
        card.pack(fill="x", padx=20, pady=10)

        label_title = tk.Label(
            card,
            text=title,
            font=("Arial", 12, "bold"),
            bg="#1e293b",
            fg="#94a3b8"
        )
        label_title.pack(anchor="w")

        label_value = tk.Label(
            card,
            textvariable=variable,
            font=("Arial", 16, "bold"),
            bg="#1e293b",
            fg="white"
        )
        label_value.pack(anchor="w", pady=5)

    # --------------------------------------------------
    # UPDATE CAMERA FRAME
    # --------------------------------------------------
    def update_frame(self):
        frame = self.cam.get_frame()

        if frame is not None:
            # Convert BGR to RGB
            rgb_frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)

            # Resize
            rgb_frame = cv2.resize(rgb_frame, (700, 500))

            # Convert to image
            img = Image.fromarray(rgb_frame)
            imgtk = ImageTk.PhotoImage(image=img)

            self.video_label.imgtk = imgtk
            self.video_label.configure(image=imgtk)

        # Check barcode
        barcode = self.cam.get_scan_result()

        if barcode:
            self.process_scan(barcode)

        # Continue updating
        self.root.after(30, self.update_frame)

    # --------------------------------------------------
    # PROCESS BARCODE
    # --------------------------------------------------
    def process_scan(self, roll_no):
        current_time = time.time()

        # Prevent duplicate scans
        if (
            self.last_scan == roll_no and
            current_time - self.last_scan_time < 3
        ):
            return

        self.last_scan = roll_no
        self.last_scan_time = current_time

        student = self.db.get_student(roll_no)

        if student:
            self.show_approved(student)
        else:
            self.show_denied(roll_no)

    # --------------------------------------------------
    # ACCESS APPROVED
    # --------------------------------------------------
    def show_approved(self, student):
        self.name_var.set(student['name'])
        self.roll_var.set(student['roll_no'])
        self.branch_var.set(student['branch'])
        self.year_var.set(student['year'])

        self.status_label.config(
            text="ACCESS APPROVED",
            bg="#14532d",
            fg="#bbf7d0"
        )

        self.time_label.config(
            text=f"Verified at: {time.strftime('%I:%M:%S %p')}"
        )

        self.db.add_entry_log(student['roll_no'], "APPROVED")

    # --------------------------------------------------
    # ACCESS DENIED
    # --------------------------------------------------
    def show_denied(self, roll_no):
        self.name_var.set("Unknown Student")
        self.roll_var.set(roll_no)
        self.branch_var.set("-")
        self.year_var.set("-")

        self.status_label.config(
            text="ACCESS DENIED",
            bg="#7f1d1d",
            fg="#fecaca"
        )

        self.time_label.config(
            text=f"Denied at: {time.strftime('%I:%M:%S %p')}"
        )

        self.db.add_entry_log(roll_no, "DENIED")

    # --------------------------------------------------
    # CLEAN EXIT
    # --------------------------------------------------
    def on_closing(self):
        self.cam.stop()
        self.db.close()
        self.root.destroy()


# ------------------------------------------------------
# RUN APPLICATION
# ------------------------------------------------------
if __name__ == "__main__":
    root = tk.Tk()

    app = SmartCampusUI(root)

    root.protocol("WM_DELETE_WINDOW", app.on_closing)

    root.mainloop()
