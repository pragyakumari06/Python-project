# ─────────────────────────────────────────────────────────────────
#  Smart Campus Entry Management System
#  utils/helpers.py  —  Shared Utility Functions
#
#  This file provides:
#      • CSV export for students and logs
#      • Timestamp formatting helpers
#      • Tkinter message dialogs (info / error / confirm)
#      • Table row coloring helper
#      • Center-window utility
# ─────────────────────────────────────────────────────────────────

import csv
import os
import datetime
import tkinter as tk
from tkinter import messagebox, filedialog


def export_students_to_csv(students, filepath=None):
    """
    Export the student list to a CSV file.

    Args:
        students  : List of sqlite3.Row or dict-like objects
        filepath  : Optional save path. If None, shows a file dialog.

    Returns:
        str or None: Path where CSV was saved, or None if cancelled/error
    """
    if not students:
        show_error("Export Failed", "No student data to export.")
        return None

    if not filepath:
        filepath = filedialog.asksaveasfilename(
            title="Save Students CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"students_{today_str()}.csv"
        )

    if not filepath:
        return None   # User cancelled dialog

    try:
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)

            # Header row
            writer.writerow(["Roll No", "Name", "Branch", "Year", "Barcode Path"])

            # Data rows
            for s in students:
                writer.writerow([
                    s["roll_no"],
                    s["name"],
                    s["branch"],
                    s["year"],
                    s["barcode_path"] or ""
                ])

        print(f"[Helpers] Students exported to: {filepath}")
        return filepath

    except Exception as e:
        show_error("Export Error", f"Failed to save CSV:\n{str(e)}")
        return None


def export_logs_to_csv(logs, filepath=None):
    """
    Export the entry logs to a CSV file.

    Args:
        logs      : List of sqlite3.Row or dict-like log objects
        filepath  : Optional save path. If None, shows a file dialog.

    Returns:
        str or None: Path where CSV was saved, or None if cancelled/error
    """
    if not logs:
        show_error("Export Failed", "No log data to export.")
        return None

    if not filepath:
        filepath = filedialog.asksaveasfilename(
            title="Save Entry Logs CSV",
            defaultextension=".csv",
            filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
            initialfile=f"entry_logs_{today_str()}.csv"
        )

    if not filepath:
        return None

    try:
        with open(filepath, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Roll No", "Name", "Entry Time", "Status"])

            for log in logs:
                writer.writerow([
                    log["id"],
                    log["roll_no"],
                    log.get("name", "Unknown"),
                    log["entry_time"],
                    log["status"]
                ])

        print(f"[Helpers] Logs exported to: {filepath}")
        return filepath

    except Exception as e:
        show_error("Export Error", f"Failed to save CSV:\n{str(e)}")
        return None


def today_str():
    """Return today's date as YYYY-MM-DD string."""
    return datetime.datetime.now().strftime("%Y-%m-%d")


def now_str():
    """Return current datetime as YYYY-MM-DD HH:MM:SS string."""
    return datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def format_time(ts_string):
    """
    Format a stored timestamp string for display.

    Args:
        ts_string (str): e.g. "2024-11-15 14:32:07"

    Returns:
        str: e.g. "15 Nov 2024, 02:32 PM"
    """
    try:
        dt = datetime.datetime.strptime(ts_string, "%Y-%m-%d %H:%M:%S")
        return dt.strftime("%d %b %Y, %I:%M %p")
    except Exception:
        return ts_string


def center_window(win, width, height):
    """
    Center a Tkinter window on the screen.

    Args:
        win    : tk.Tk or tk.Toplevel window
        width  : Desired window width
        height : Desired window height
    """
    win.update_idletasks()
    sw = win.winfo_screenwidth()
    sh = win.winfo_screenheight()
    x  = (sw - width)  // 2
    y  = (sh - height) // 2
    win.geometry(f"{width}x{height}+{x}+{y}")


def show_info(title, message):
    """Show an information messagebox."""
    messagebox.showinfo(title, message)


def show_error(title, message):
    """Show an error messagebox."""
    messagebox.showerror(title, message)


def show_confirm(title, message):
    """
    Show a yes/no confirmation dialog.

    Returns:
        bool: True if user clicked Yes
    """
    return messagebox.askyesno(title, message)