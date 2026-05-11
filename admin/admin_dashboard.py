# ─────────────────────────────────────────────────────────────────
#  Smart Campus Entry Management System
#  admin/admin_dashboard.py  —  Admin Dashboard (Main Admin Screen)
#
#  This file is the full admin control panel. It contains:
#
#  TAB 1 — Students
#      • Live searchable student table (all students)
#      • Add / Edit / Delete student buttons
#      • Generate barcode for selected student
#      • Export all students to CSV
#
#  TAB 2 — Entry Logs
#      • Full entry log table (newest first)
#      • Clear all logs button
#      • Export logs to CSV
#
#  TAB 3 — Statistics Dashboard
#      • Total students registered
#      • Total scans / Approved / Denied / Today
#      • Visual stat cards
#
#  Header:
#      • Logged-in admin name
#      • Live clock
#      • Logout button
# ─────────────────────────────────────────────────────────────────

import tkinter as tk
from tkinter import ttk
import sys
import os
import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database.db import DatabaseManager
from barcodes.barcode_generator import BarcodeGenerator
from admin.student_manager import AddStudentDialog, EditStudentDialog
from utils.helpers import (
    export_students_to_csv, export_logs_to_csv,
    show_info, show_error, show_confirm, center_window
)

# ── Color palette ─────────────────────────────────────────────────
COLORS = {
    "bg_dark":        "#0f1117",
    "bg_panel":       "#1a1d2e",
    "bg_card":        "#252837",
    "accent_blue":    "#3b82f6",
    "accent_green":   "#22c55e",
    "accent_red":     "#ef4444",
    "accent_yellow":  "#f59e0b",
    "accent_purple":  "#a855f7",
    "text_primary":   "#f1f5f9",
    "text_secondary": "#94a3b8",
    "text_muted":     "#475569",
    "border":         "#2d3748",
    "row_even":       "#1e2130",
    "row_odd":        "#252837",
    "row_selected":   "#1d3a5f",
}

# ── Treeview column definitions ───────────────────────────────────
STUDENT_COLS = [
    ("roll_no",      "Roll No",     110),
    ("name",         "Name",        180),
    ("branch",       "Branch",       80),
    ("year",         "Year",         50),
    ("barcode_path", "Barcode",     120),
]

LOG_COLS = [
    ("id",         "ID",          45),
    ("roll_no",    "Roll No",    110),
    ("name",       "Name",       160),
    ("entry_time", "Date & Time",165),
    ("status",     "Status",      90),
]


class AdminDashboard:
    """
    Full admin control panel window.

    Usage (from AdminLogin):
        dash = AdminDashboard(toplevel_win, username="admin",
                              on_close_callback=fn)
    """

    def __init__(self, root, username="admin", on_close_callback=None):
        self.root              = root
        self.username          = username
        self.on_close_callback = on_close_callback

        self.db  = DatabaseManager()
        self.gen = BarcodeGenerator()

        # ── Window config ─────────────────────────────────────────
        self.root.title(f"Admin Dashboard — {username}")
        self.root.configure(bg=COLORS["bg_dark"])
        center_window(self.root, 1150, 720)
        self.root.resizable(True, True)
        self.root.minsize(900, 600)

        # ── Build UI ──────────────────────────────────────────────
        self._build_header()
        self._build_tabs()
        self._update_clock()

        # ── Load initial data ─────────────────────────────────────
        self._load_students()
        self._load_logs()
        self._load_stats()

        self.root.protocol("WM_DELETE_WINDOW", self._on_close)
        print(f"[Dashboard] Opened for user: {username}")

    # ─────────────────────────────────────────────────────────────
    #  HEADER
    # ─────────────────────────────────────────────────────────────

    def _build_header(self):
        """Top header bar with title, admin name, clock, logout."""
        hdr = tk.Frame(self.root, bg="#192035", height=58)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        # Left: title
        tk.Label(
            hdr, text="🎓  Smart Campus  —  Admin Dashboard",
            bg="#192035", fg=COLORS["text_primary"],
            font=("Segoe UI", 14, "bold")
        ).pack(side="left", padx=20, pady=14)

        # Right: logout button
        tk.Button(
            hdr, text="⎋  Logout",
            bg=COLORS["accent_red"], fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat", cursor="hand2",
            padx=12, pady=5,
            command=self._on_close
        ).pack(side="right", padx=16, pady=14)

        # Right: clock
        self.clock_lbl = tk.Label(
            hdr, text="",
            bg="#192035", fg=COLORS["text_muted"],
            font=("Segoe UI", 9)
        )
        self.clock_lbl.pack(side="right", padx=12)

        # Right: logged in as
        tk.Label(
            hdr, text=f"👤  {self.username}",
            bg="#192035", fg=COLORS["text_secondary"],
            font=("Segoe UI", 9)
        ).pack(side="right", padx=4)

    # ─────────────────────────────────────────────────────────────
    #  TABS
    # ─────────────────────────────────────────────────────────────

    def _build_tabs(self):
        """Build the 3-tab notebook: Students | Logs | Statistics."""
        style = ttk.Style()
        style.theme_use("clam")
        style.configure(
            "Dark.TNotebook",
            background=COLORS["bg_dark"],
            borderwidth=0
        )
        style.configure(
            "Dark.TNotebook.Tab",
            background=COLORS["bg_card"],
            foreground=COLORS["text_secondary"],
            padding=[20, 8],
            font=("Segoe UI", 10)
        )
        style.map(
            "Dark.TNotebook.Tab",
            background=[("selected", COLORS["accent_blue"])],
            foreground=[("selected", "white")]
        )

        self.notebook = ttk.Notebook(self.root, style="Dark.TNotebook")
        self.notebook.pack(fill="both", expand=True, padx=10, pady=(8, 10))

        # Tab frames
        self.tab_students = tk.Frame(self.notebook, bg=COLORS["bg_dark"])
        self.tab_logs     = tk.Frame(self.notebook, bg=COLORS["bg_dark"])
        self.tab_stats    = tk.Frame(self.notebook, bg=COLORS["bg_dark"])

        self.notebook.add(self.tab_students, text="👥  Students")
        self.notebook.add(self.tab_logs,     text="📋  Entry Logs")
        self.notebook.add(self.tab_stats,    text="📊  Statistics")

        self._build_students_tab()
        self._build_logs_tab()
        self._build_stats_tab()

    # ─────────────────────────────────────────────────────────────
    #  TAB 1 — STUDENTS
    # ─────────────────────────────────────────────────────────────

    def _build_students_tab(self):
        tab = self.tab_students

        # ── Toolbar ───────────────────────────────────────────────
        toolbar = tk.Frame(tab, bg=COLORS["bg_dark"])
        toolbar.pack(fill="x", padx=10, pady=(10, 6))

        # Action buttons (left side)
        btn_cfg = dict(relief="flat", cursor="hand2",
                       font=("Segoe UI", 9, "bold"), padx=12, pady=6)

        tk.Button(toolbar, text="➕  Add Student",
                  bg=COLORS["accent_blue"], fg="white",
                  command=self._add_student, **btn_cfg
                  ).pack(side="left", padx=(0, 6))

        tk.Button(toolbar, text="✏️  Edit",
                  bg=COLORS["accent_yellow"], fg="white",
                  command=self._edit_student, **btn_cfg
                  ).pack(side="left", padx=(0, 6))

        tk.Button(toolbar, text="🗑  Delete",
                  bg=COLORS["accent_red"], fg="white",
                  command=self._delete_student, **btn_cfg
                  ).pack(side="left", padx=(0, 6))

        tk.Button(toolbar, text="🏷  Generate Barcode",
                  bg="#7c3aed", fg="white",
                  command=self._generate_barcode, **btn_cfg
                  ).pack(side="left", padx=(0, 6))

        tk.Button(toolbar, text="📥  Export CSV",
                  bg=COLORS["accent_green"], fg="white",
                  command=self._export_students_csv, **btn_cfg
                  ).pack(side="left", padx=(0, 6))

        # Search bar (right side)
        search_frame = tk.Frame(toolbar, bg=COLORS["bg_dark"])
        search_frame.pack(side="right")

        tk.Label(search_frame, text="🔍",
                 bg=COLORS["bg_dark"], fg=COLORS["text_muted"],
                 font=("Segoe UI", 11)).pack(side="left")

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *a: self._search_students())

        search_entry = tk.Entry(
            search_frame, textvariable=self.search_var,
            bg=COLORS["bg_card"], fg=COLORS["text_primary"],
            insertbackground=COLORS["text_primary"],
            relief="flat", font=("Segoe UI", 10),
            width=22
        )
        search_entry.pack(side="left", ipady=5, padx=6)

        tk.Button(search_frame, text="✕",
                  bg=COLORS["bg_card"], fg=COLORS["text_muted"],
                  relief="flat", cursor="hand2",
                  font=("Segoe UI", 9),
                  command=lambda: self.search_var.set("")
                  ).pack(side="left")

        # ── Student table ─────────────────────────────────────────
        table_frame = tk.Frame(tab, bg=COLORS["bg_dark"])
        table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.student_tree = self._build_treeview(
            table_frame, STUDENT_COLS
        )

        # Status bar below table
        self.student_count_lbl = tk.Label(
            tab, text="",
            bg=COLORS["bg_dark"], fg=COLORS["text_muted"],
            font=("Segoe UI", 8), anchor="w"
        )
        self.student_count_lbl.pack(fill="x", padx=12, pady=(0, 4))

    # ─────────────────────────────────────────────────────────────
    #  TAB 2 — ENTRY LOGS
    # ─────────────────────────────────────────────────────────────

    def _build_logs_tab(self):
        tab = self.tab_logs

        # Toolbar
        toolbar = tk.Frame(tab, bg=COLORS["bg_dark"])
        toolbar.pack(fill="x", padx=10, pady=(10, 6))

        btn_cfg = dict(relief="flat", cursor="hand2",
                       font=("Segoe UI", 9, "bold"), padx=12, pady=6)

        tk.Button(toolbar, text="🔄  Refresh",
                  bg=COLORS["accent_blue"], fg="white",
                  command=self._load_logs, **btn_cfg
                  ).pack(side="left", padx=(0, 6))

        tk.Button(toolbar, text="📥  Export CSV",
                  bg=COLORS["accent_green"], fg="white",
                  command=self._export_logs_csv, **btn_cfg
                  ).pack(side="left", padx=(0, 6))

        tk.Button(toolbar, text="🗑  Clear All Logs",
                  bg=COLORS["accent_red"], fg="white",
                  command=self._clear_logs, **btn_cfg
                  ).pack(side="left", padx=(0, 6))

        # Log table
        table_frame = tk.Frame(tab, bg=COLORS["bg_dark"])
        table_frame.pack(fill="both", expand=True, padx=10, pady=(0, 10))

        self.log_tree = self._build_treeview(table_frame, LOG_COLS)

        # Status bar
        self.log_count_lbl = tk.Label(
            tab, text="",
            bg=COLORS["bg_dark"], fg=COLORS["text_muted"],
            font=("Segoe UI", 8), anchor="w"
        )
        self.log_count_lbl.pack(fill="x", padx=12, pady=(0, 4))

    # ─────────────────────────────────────────────────────────────
    #  TAB 3 — STATISTICS
    # ─────────────────────────────────────────────────────────────

    def _build_stats_tab(self):
        tab = self.tab_stats

        # Refresh button
        tk.Button(
            tab, text="🔄  Refresh Statistics",
            bg=COLORS["accent_blue"], fg="white",
            font=("Segoe UI", 9, "bold"),
            relief="flat", cursor="hand2",
            padx=12, pady=6,
            command=self._load_stats
        ).pack(anchor="ne", padx=14, pady=12)

        # Stat cards container
        self.stats_frame = tk.Frame(tab, bg=COLORS["bg_dark"])
        self.stats_frame.pack(fill="both", expand=True, padx=20)

        # Placeholder labels — populated in _load_stats()
        self.stat_labels = {}

        stat_defs = [
            ("total_students", "👥  Total Students",  COLORS["accent_blue"]),
            ("total_scans",    "📡  Total Scans",     COLORS["accent_purple"]),
            ("approved",       "✅  Approved",        COLORS["accent_green"]),
            ("denied",         "❌  Denied",          COLORS["accent_red"]),
            ("today_scans",    "📅  Scans Today",     COLORS["accent_yellow"]),
        ]

        # Build 2-column grid of stat cards
        for i, (key, label, color) in enumerate(stat_defs):
            row = i // 2
            col = i % 2

            card = tk.Frame(
                self.stats_frame,
                bg=COLORS["bg_card"],
                highlightbackground=color,
                highlightthickness=2,
                padx=24, pady=20
            )
            card.grid(row=row, column=col, padx=12, pady=10, sticky="nsew")
            self.stats_frame.columnconfigure(col, weight=1)

            tk.Label(
                card, text=label,
                bg=COLORS["bg_card"], fg=COLORS["text_secondary"],
                font=("Segoe UI", 11)
            ).pack(anchor="w")

            val_lbl = tk.Label(
                card, text="—",
                bg=COLORS["bg_card"], fg=color,
                font=("Segoe UI", 36, "bold")
            )
            val_lbl.pack(anchor="w", pady=(6, 0))

            self.stat_labels[key] = val_lbl

    # ─────────────────────────────────────────────────────────────
    #  TREEVIEW HELPER
    # ─────────────────────────────────────────────────────────────

    def _build_treeview(self, parent, columns):
        """
        Build a styled dark-theme Treeview table with scrollbar.

        Args:
            parent  : Frame to pack into
            columns : List of (col_id, heading_text, width) tuples

        Returns:
            ttk.Treeview widget
        """
        style = ttk.Style()
        style.configure("Dark.Treeview",
                         background=COLORS["bg_card"],
                         foreground=COLORS["text_primary"],
                         fieldbackground=COLORS["bg_card"],
                         borderwidth=0,
                         rowheight=28,
                         font=("Segoe UI", 9))
        style.configure("Dark.Treeview.Heading",
                         background=COLORS["bg_panel"],
                         foreground=COLORS["text_secondary"],
                         font=("Segoe UI", 9, "bold"),
                         relief="flat")
        style.map("Dark.Treeview",
                  background=[("selected", COLORS["row_selected"])],
                  foreground=[("selected", "white")])

        col_ids = [c[0] for c in columns]

        tree = ttk.Treeview(
            parent,
            columns=col_ids,
            show="headings",
            style="Dark.Treeview",
            selectmode="browse"
        )

        for col_id, heading, width in columns:
            tree.heading(col_id, text=heading,
                         command=lambda c=col_id: self._sort_tree(tree, c, False))
            tree.column(col_id, width=width, anchor="w", minwidth=40)

        # Scrollbars
        vsb = ttk.Scrollbar(parent, orient="vertical",   command=tree.yview)
        hsb = ttk.Scrollbar(parent, orient="horizontal", command=tree.xview)
        tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid( row=0, column=1, sticky="ns")
        hsb.grid( row=1, column=0, sticky="ew")

        parent.rowconfigure(0, weight=1)
        parent.columnconfigure(0, weight=1)

        # Alternating row colors
        tree.tag_configure("even", background=COLORS["row_even"])
        tree.tag_configure("odd",  background=COLORS["row_odd"])
        tree.tag_configure("approved", foreground=COLORS["accent_green"])
        tree.tag_configure("denied",   foreground=COLORS["accent_red"])

        return tree

    def _sort_tree(self, tree, col, reverse):
        """Sort treeview by clicking a column header."""
        data = [(tree.set(k, col), k) for k in tree.get_children("")]
        data.sort(reverse=reverse)
        for i, (_, k) in enumerate(data):
            tree.move(k, "", i)
        tree.heading(col, command=lambda: self._sort_tree(tree, col, not reverse))

    # ─────────────────────────────────────────────────────────────
    #  DATA LOADING
    # ─────────────────────────────────────────────────────────────

    def _load_students(self, keyword=""):
        """Reload the student table from database."""
        self.student_tree.delete(*self.student_tree.get_children())

        students = (self.db.search_students(keyword)
                    if keyword else self.db.get_all_students())

        for i, s in enumerate(students):
            tag  = "even" if i % 2 == 0 else "odd"
            path = os.path.basename(s["barcode_path"]) if s["barcode_path"] else "—"
            self.student_tree.insert("", "end", iid=s["roll_no"], tags=(tag,),
                values=(
                    s["roll_no"], s["name"], s["branch"],
                    f"Year {s['year']}", path
                ))

        count = len(students)
        self.student_count_lbl.config(
            text=f"  {count} student{'s' if count != 1 else ''} found"
        )

    def _load_logs(self):
        """Reload the entry logs table from database."""
        self.log_tree.delete(*self.log_tree.get_children())
        logs = self.db.get_all_logs()

        for i, log in enumerate(logs):
            tag    = "even" if i % 2 == 0 else "odd"
            status = log["status"]
            status_tag = "approved" if status == "APPROVED" else "denied"

            self.log_tree.insert("", "end", tags=(tag, status_tag),
                values=(
                    log["id"],
                    log["roll_no"],
                    log["name"],
                    log["entry_time"],
                    f"{'✅' if status == 'APPROVED' else '❌'}  {status}"
                ))

        count = len(logs)
        self.log_count_lbl.config(
            text=f"  {count} log entr{'ies' if count != 1 else 'y'}"
        )

    def _load_stats(self):
        """Reload statistics tab values."""
        stats = self.db.get_log_stats()
        stats["total_students"] = self.db.get_total_students()

        for key, lbl in self.stat_labels.items():
            lbl.config(text=str(stats.get(key, "—")))

    def _search_students(self):
        """Called on every keypress in the search box."""
        keyword = self.search_var.get().strip()
        self._load_students(keyword)

    # ─────────────────────────────────────────────────────────────
    #  STUDENT ACTIONS
    # ─────────────────────────────────────────────────────────────

    def _get_selected_student(self):
        """
        Return the selected student row from the table, or None.
        Shows an error message if nothing is selected.
        """
        selected = self.student_tree.selection()
        if not selected:
            show_error("No Selection", "Please select a student from the table first.")
            return None
        roll_no = selected[0]   # iid = roll_no
        return self.db.get_student(roll_no)

    def _add_student(self):
        """Open the Add Student dialog."""
        dlg = AddStudentDialog(self.root, self.db)
        self.root.wait_window(dlg.window)
        if dlg.saved:
            self._load_students()
            self._load_stats()

    def _edit_student(self):
        """Open the Edit Student dialog for the selected row."""
        student = self._get_selected_student()
        if not student:
            return
        dlg = EditStudentDialog(self.root, self.db, student)
        self.root.wait_window(dlg.window)
        if dlg.saved:
            self._load_students(self.search_var.get())
            self._load_stats()

    def _delete_student(self):
        """Delete the selected student after confirmation."""
        student = self._get_selected_student()
        if not student:
            return

        confirmed = show_confirm(
            "Confirm Delete",
            f"Delete student:\n\n"
            f"  {student['name']}  ({student['roll_no']})\n\n"
            f"This will also delete their barcode image.\n"
            f"Entry logs will be kept.\n\nAre you sure?"
        )
        if not confirmed:
            return

        success, msg = self.db.delete_student(student["roll_no"])
        if success:
            # Remove barcode image file
            self.gen.delete_barcode(student["roll_no"])
            self._load_students(self.search_var.get())
            self._load_stats()
            show_info("Deleted", msg)
        else:
            show_error("Delete Failed", msg)

    def _generate_barcode(self):
        """Generate (or regenerate) barcode for the selected student."""
        student = self._get_selected_student()
        if not student:
            return

        path = self.gen.generate(student["roll_no"], student["name"])
        if path:
            self.db.update_barcode_path(student["roll_no"], path)
            self._load_students(self.search_var.get())
            show_info("Barcode Generated",
                      f"✅ Barcode saved:\n{os.path.basename(path)}\n\n"
                      f"Location:\n{path}")
        else:
            show_error("Barcode Error", "Failed to generate barcode.")

    def _export_students_csv(self):
        """Export all students to CSV file."""
        students = self.db.get_all_students()
        path = export_students_to_csv(students)
        if path:
            show_info("Export Successful",
                      f"✅ Students exported to:\n{path}")

    # ─────────────────────────────────────────────────────────────
    #  LOG ACTIONS
    # ─────────────────────────────────────────────────────────────

    def _clear_logs(self):
        """Clear all entry logs after confirmation."""
        confirmed = show_confirm(
            "Clear All Logs",
            "⚠ This will permanently delete ALL entry log records.\n\n"
            "This action cannot be undone.\n\nAre you sure?"
        )
        if not confirmed:
            return

        success, msg = self.db.clear_all_logs()
        if success:
            self._load_logs()
            self._load_stats()
            show_info("Logs Cleared", "✅ All entry logs have been deleted.")
        else:
            show_error("Error", msg)

    def _export_logs_csv(self):
        """Export all entry logs to CSV file."""
        logs = self.db.get_all_logs()
        path = export_logs_to_csv(logs)
        if path:
            show_info("Export Successful",
                      f"✅ Logs exported to:\n{path}")

    # ─────────────────────────────────────────────────────────────
    #  CLOCK & CLOSE
    # ─────────────────────────────────────────────────────────────

    def _update_clock(self):
        now = datetime.datetime.now()
        self.clock_lbl.config(text=now.strftime("%d %b %Y   %I:%M:%S %p"))
        self.root.after(1000, self._update_clock)

    def _on_close(self):
        """Clean shutdown: close DB, destroy window, call callback."""
        self.db.close()
        if self.on_close_callback:
            self.on_close_callback()
        self.root.destroy()


# ── Standalone launcher ───────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    AdminDashboard(root, username="admin")
    root.mainloop()