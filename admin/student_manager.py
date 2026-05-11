# ─────────────────────────────────────────────────────────────────
#  Smart Campus Entry Management System
#  admin/student_manager.py  —  Student CRUD Dialog Windows
#
#  Contains:
#      • AddStudentDialog  — modal form to add a new student
#      • EditStudentDialog — modal form to edit an existing student
#
#  Both dialogs validate inputs, save to DB, optionally generate
#  barcodes, and signal the caller to refresh the student table.
# ─────────────────────────────────────────────────────────────────

import tkinter as tk
from tkinter import ttk
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db import DatabaseManager
from barcodes.barcode_generator import BarcodeGenerator
from utils.validation import validate_student_form
from utils.helpers import show_info, show_error, center_window

# ── Color palette ─────────────────────────────────────────────────
COLORS = {
    "bg_dark":        "#0f1117",
    "bg_card":        "#252837",
    "bg_input":       "#1e2130",
    "accent_blue":    "#3b82f6",
    "accent_green":   "#22c55e",
    "accent_red":     "#ef4444",
    "text_primary":   "#f1f5f9",
    "text_secondary": "#94a3b8",
    "text_muted":     "#475569",
    "border":         "#2d3748",
    "border_focus":   "#3b82f6",
}

BRANCH_OPTIONS = ["CSE", "ECE", "MECH", "CIVIL", "IT", "AIDS", "EEE", "CHEM", "OTHER"]
YEAR_OPTIONS   = ["1", "2", "3", "4"]


# ─────────────────────────────────────────────────────────────────
#  SHARED FIELD BUILDER
# ─────────────────────────────────────────────────────────────────

def _build_entry_field(parent, label_text, var, first_ref=None):
    """
    Build a styled label + entry field pair.

    Args:
        parent     : Frame to pack into
        label_text : Text label above the field
        var        : tk.StringVar to bind
        first_ref  : List — first entry is appended here for focus

    Returns:
        tk.Entry widget
    """
    tk.Label(
        parent, text=label_text,
        bg=COLORS["bg_dark"], fg=COLORS["text_secondary"],
        font=("Segoe UI", 9, "bold")
    ).pack(anchor="w", pady=(8, 2))

    row = tk.Frame(
        parent, bg=COLORS["bg_input"],
        highlightbackground=COLORS["border"],
        highlightthickness=1
    )
    row.pack(fill="x")

    entry = tk.Entry(
        row, textvariable=var,
        bg=COLORS["bg_input"], fg=COLORS["text_primary"],
        insertbackground=COLORS["text_primary"],
        relief="flat", font=("Segoe UI", 10)
    )
    entry.pack(fill="x", padx=10, pady=7)

    entry.bind("<FocusIn>",  lambda e: row.config(highlightbackground=COLORS["border_focus"]))
    entry.bind("<FocusOut>", lambda e: row.config(highlightbackground=COLORS["border"]))

    if first_ref is not None and len(first_ref) == 0:
        first_ref.append(entry)

    return entry


# ─────────────────────────────────────────────────────────────────
#  ADD STUDENT DIALOG
# ─────────────────────────────────────────────────────────────────

class AddStudentDialog:
    """
    Modal dialog window to add a new student.

    Usage:
        dlg = AddStudentDialog(parent_window, db_instance)
        parent_window.wait_window(dlg.window)
        if dlg.saved:
            refresh_student_table()
    """

    def __init__(self, parent, db: DatabaseManager):
        self.parent = parent
        self.db     = db
        self.gen    = BarcodeGenerator()
        self.saved  = False          # True after successful save

        # ── Window ────────────────────────────────────────────────
        self.window = tk.Toplevel(parent)
        self.window.title("Add New Student")
        self.window.configure(bg=COLORS["bg_dark"])
        self.window.grab_set()       # Block parent until closed
        self.window.resizable(False, False)
        center_window(self.window, 460, 460)

        self._build_ui()

        # Keyboard shortcuts
        self.window.bind("<Return>", lambda e: self._save())
        self.window.bind("<Escape>", lambda e: self.window.destroy())

    def _build_ui(self):
        # ── Header bar ────────────────────────────────────────────
        hdr = tk.Frame(self.window, bg="#192035", height=50)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(
            hdr, text="➕  Add New Student",
            bg="#192035", fg=COLORS["text_primary"],
            font=("Segoe UI", 13, "bold")
        ).pack(side="left", padx=16, pady=12)

        # ── Form body ─────────────────────────────────────────────
        body = tk.Frame(self.window, bg=COLORS["bg_dark"])
        body.pack(fill="both", expand=True, padx=24, pady=16)

        first_ref = []

        self.roll_var   = tk.StringVar()
        self.name_var   = tk.StringVar()
        self.branch_var = tk.StringVar(value=BRANCH_OPTIONS[0])
        self.year_var   = tk.StringVar(value="1")

        _build_entry_field(body, "Roll Number  (e.g. 24BCON1001)", self.roll_var, first_ref)
        _build_entry_field(body, "Full Name    (e.g. Aarav Sharma)", self.name_var, first_ref)

        # Branch
        tk.Label(body, text="Branch *",
                 bg=COLORS["bg_dark"], fg=COLORS["text_secondary"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(8, 2))
        ttk.Combobox(body, textvariable=self.branch_var, values=BRANCH_OPTIONS,
                     state="readonly", font=("Segoe UI", 10)).pack(fill="x", ipady=4)

        # Year
        tk.Label(body, text="Year of Study *",
                 bg=COLORS["bg_dark"], fg=COLORS["text_secondary"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(8, 2))
        ttk.Combobox(body, textvariable=self.year_var, values=YEAR_OPTIONS,
                     state="readonly", font=("Segoe UI", 10)).pack(fill="x", ipady=4)

        # Barcode checkbox
        self.gen_barcode = tk.BooleanVar(value=True)
        tk.Checkbutton(
            body, text="Auto-generate barcode after saving",
            variable=self.gen_barcode,
            bg=COLORS["bg_dark"], fg=COLORS["text_secondary"],
            selectcolor=COLORS["bg_card"],
            activebackground=COLORS["bg_dark"],
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(12, 0))

        # Error label
        self.error_var = tk.StringVar()
        tk.Label(body, textvariable=self.error_var,
                 bg=COLORS["bg_dark"], fg=COLORS["accent_red"],
                 font=("Segoe UI", 9), wraplength=400
                 ).pack(anchor="w", pady=(4, 0))

        # ── Buttons ───────────────────────────────────────────────
        btns = tk.Frame(self.window, bg=COLORS["bg_dark"])
        btns.pack(fill="x", padx=24, pady=(0, 16))

        tk.Button(btns, text="💾  Save Student",
                  bg=COLORS["accent_blue"], fg="white",
                  font=("Segoe UI", 10, "bold"), relief="flat",
                  cursor="hand2", padx=16, pady=8,
                  command=self._save).pack(side="left")

        tk.Button(btns, text="Cancel",
                  bg=COLORS["bg_card"], fg=COLORS["text_secondary"],
                  font=("Segoe UI", 10), relief="flat",
                  cursor="hand2", padx=16, pady=8,
                  command=self.window.destroy).pack(side="left", padx=8)

        # Set initial focus
        if first_ref:
            self.window.after(100, first_ref[0].focus_set)

    def _save(self):
        roll   = self.roll_var.get().strip().upper()
        name   = self.name_var.get().strip()
        branch = self.branch_var.get().strip()
        year   = self.year_var.get().strip()

        valid, msg = validate_student_form(roll, name, branch, year)
        if not valid:
            self.error_var.set(f"⚠  {msg}")
            return

        success, result_msg = self.db.add_student(roll, name, branch, year)
        if not success:
            self.error_var.set(f"⚠  {result_msg}")
            return

        # Barcode generation
        barcode_path = ""
        if self.gen_barcode.get():
            barcode_path = self.gen.generate(roll, name) or ""
            if barcode_path:
                self.db.update_barcode_path(roll, barcode_path)

        self.saved = True
        self.window.destroy()
        show_info("Student Added",
                  f"✅  {name}  ({roll})  added successfully."
                  + ("\n🏷  Barcode saved to generated_barcodes/" if barcode_path else ""))


# ─────────────────────────────────────────────────────────────────
#  EDIT STUDENT DIALOG
# ─────────────────────────────────────────────────────────────────

class EditStudentDialog:
    """
    Modal dialog to edit an existing student's details.
    Roll number is displayed but NOT editable (it is the primary key).

    Usage:
        dlg = EditStudentDialog(parent_window, db_instance, student_row)
        parent_window.wait_window(dlg.window)
        if dlg.saved:
            refresh_student_table()
    """

    def __init__(self, parent, db: DatabaseManager, student):
        self.parent  = parent
        self.db      = db
        self.gen     = BarcodeGenerator()
        self.student = student
        self.saved   = False

        self.window = tk.Toplevel(parent)
        self.window.title(f"Edit Student — {student['roll_no']}")
        self.window.configure(bg=COLORS["bg_dark"])
        self.window.grab_set()
        self.window.resizable(False, False)
        center_window(self.window, 460, 430)

        self._build_ui()
        self.window.bind("<Return>", lambda e: self._save())
        self.window.bind("<Escape>", lambda e: self.window.destroy())

    def _build_ui(self):
        # Header
        hdr = tk.Frame(self.window, bg="#192035", height=50)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)
        tk.Label(
            hdr, text=f"✏️  Edit Student — {self.student['roll_no']}",
            bg="#192035", fg=COLORS["text_primary"],
            font=("Segoe UI", 13, "bold")
        ).pack(side="left", padx=16, pady=12)

        body = tk.Frame(self.window, bg=COLORS["bg_dark"])
        body.pack(fill="both", expand=True, padx=24, pady=16)

        # Roll number display (read-only)
        tk.Label(body, text="Roll Number  (read-only)",
                 bg=COLORS["bg_dark"], fg=COLORS["text_muted"],
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(0, 2))
        ro = tk.Frame(body, bg=COLORS["bg_card"],
                      highlightbackground=COLORS["border"], highlightthickness=1)
        ro.pack(fill="x")
        tk.Label(ro, text=self.student["roll_no"],
                 bg=COLORS["bg_card"], fg=COLORS["text_muted"],
                 font=("Segoe UI", 10), anchor="w"
                 ).pack(fill="x", padx=10, pady=7)

        first_ref = []
        self.name_var   = tk.StringVar(value=self.student["name"])
        self.branch_var = tk.StringVar(value=self.student["branch"])
        self.year_var   = tk.StringVar(value=str(self.student["year"]))

        _build_entry_field(body, "Full Name *", self.name_var, first_ref)

        # Branch
        tk.Label(body, text="Branch *",
                 bg=COLORS["bg_dark"], fg=COLORS["text_secondary"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(8, 2))
        ttk.Combobox(body, textvariable=self.branch_var, values=BRANCH_OPTIONS,
                     state="readonly", font=("Segoe UI", 10)).pack(fill="x", ipady=4)

        # Year
        tk.Label(body, text="Year of Study *",
                 bg=COLORS["bg_dark"], fg=COLORS["text_secondary"],
                 font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(8, 2))
        ttk.Combobox(body, textvariable=self.year_var, values=YEAR_OPTIONS,
                     state="readonly", font=("Segoe UI", 10)).pack(fill="x", ipady=4)

        # Regenerate barcode
        self.regen_var = tk.BooleanVar(value=False)
        tk.Checkbutton(
            body, text="Regenerate barcode after saving",
            variable=self.regen_var,
            bg=COLORS["bg_dark"], fg=COLORS["text_secondary"],
            selectcolor=COLORS["bg_card"],
            activebackground=COLORS["bg_dark"],
            font=("Segoe UI", 9)
        ).pack(anchor="w", pady=(10, 0))

        self.error_var = tk.StringVar()
        tk.Label(body, textvariable=self.error_var,
                 bg=COLORS["bg_dark"], fg=COLORS["accent_red"],
                 font=("Segoe UI", 9)
                 ).pack(anchor="w", pady=(4, 0))

        # Buttons
        btns = tk.Frame(self.window, bg=COLORS["bg_dark"])
        btns.pack(fill="x", padx=24, pady=(0, 16))

        tk.Button(btns, text="💾  Save Changes",
                  bg=COLORS["accent_blue"], fg="white",
                  font=("Segoe UI", 10, "bold"), relief="flat",
                  cursor="hand2", padx=16, pady=8,
                  command=self._save).pack(side="left")

        tk.Button(btns, text="Cancel",
                  bg=COLORS["bg_card"], fg=COLORS["text_secondary"],
                  font=("Segoe UI", 10), relief="flat",
                  cursor="hand2", padx=16, pady=8,
                  command=self.window.destroy).pack(side="left", padx=8)

        if first_ref:
            self.window.after(100, first_ref[0].focus_set)

    def _save(self):
        roll   = self.student["roll_no"]
        name   = self.name_var.get().strip()
        branch = self.branch_var.get().strip()
        year   = self.year_var.get().strip()

        valid, msg = validate_student_form(roll, name, branch, year)
        if not valid:
            self.error_var.set(f"⚠  {msg}")
            return

        barcode_path = None
        if self.regen_var.get():
            barcode_path = self.gen.generate(roll, name)

        success, result_msg = self.db.update_student(
            roll, name, branch, year, barcode_path
        )
        if not success:
            self.error_var.set(f"⚠  {result_msg}")
            return

        self.saved = True
        self.window.destroy()
        show_info("Student Updated",
                  f"✅  {name} updated successfully."
                  + ("\n🏷  Barcode regenerated." if barcode_path else ""))