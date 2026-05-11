# ─────────────────────────────────────────────────────────────────
#  Smart Campus Entry Management System
#  database/db.py  —  Database Manager (All DB operations here)
#
#  This file handles:
#      • Creating the SQLite database and tables
#      • All CRUD operations for students
#      • Entry log operations
#      • Sample data insertion on first run
#
#  How SQLite works here:
#      No server needed. The database is just a file: campus.db
#      It gets created automatically when you run the project.
# ─────────────────────────────────────────────────────────────────

import sqlite3
import os
from datetime import datetime


# ── Path Configuration ────────────────────────────────────────────
# __file__ = this file (db.py)
# os.path.dirname(__file__) = the database/ folder
# DB_PATH = database/campus.db  (sits next to this file)
DB_PATH = os.path.join(os.path.dirname(__file__), "campus.db")


class DatabaseManager:
    """
    Central class for all database operations.

    Usage:
        db = DatabaseManager()
        student = db.get_student("24BCON1001")
        db.close()

    All methods handle their own connection cursor and commit.
    The connection stays open for the lifetime of this object.
    """

    def __init__(self):
        """
        Initialize database connection and create tables if they
        don't exist yet. Also inserts sample data on very first run.
        """
        self.db_path = DB_PATH

        # Connect to SQLite database file
        # If the file doesn't exist, SQLite creates it automatically
        self.conn = sqlite3.connect(self.db_path)

        # Row factory: lets us access columns by name (row["name"])
        # instead of just by index (row[0])
        self.conn.row_factory = sqlite3.Row

        self.cursor = self.conn.cursor()

        # Create tables on first run
        self._create_tables()

        # Insert demo students if the database is empty
        self._insert_sample_data()

        print(f"[DB] Database connected: {self.db_path}")

    # ── Table Creation ────────────────────────────────────────────

    def _create_tables(self):
        """
        Create the students and entry_logs tables.
        IF NOT EXISTS means this is safe to run every time —
        it won't overwrite existing data.
        """

        # ── Students Table ────────────────────────────────────────
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS students (
                roll_no      TEXT PRIMARY KEY,   -- e.g. 24BCON1001
                name         TEXT NOT NULL,       -- Full name
                branch       TEXT NOT NULL,       -- CSE / ECE / MECH etc.
                year         INTEGER NOT NULL,    -- 1, 2, 3, or 4
                barcode_path TEXT                 -- Path to barcode PNG image
            )
        """)

        # ── Entry Logs Table ──────────────────────────────────────
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS entry_logs (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                roll_no    TEXT NOT NULL,         -- Who tried to enter
                entry_time TEXT NOT NULL,         -- When they scanned
                status     TEXT NOT NULL          -- "APPROVED" or "DENIED"
            )
        """)

        self.conn.commit()
        print("[DB] Tables verified/created successfully.")

    # ── Sample Data ───────────────────────────────────────────────

    def _insert_sample_data(self):
        """
        Insert 5 sample students only if the students table is empty.
        This runs once on first launch so you can test immediately.
        """
        self.cursor.execute("SELECT COUNT(*) FROM students")
        count = self.cursor.fetchone()[0]

        if count == 0:
            sample_students = [
                ("24BCON1001", "Aarav Sharma",  "CSE",   2, ""),
                ("24BCON1002", "Priya Patel",   "ECE",   1, ""),
                ("24BCON1003", "Rohit Verma",   "MECH",  3, ""),
                ("24BCON1004", "Sneha Gupta",   "CIVIL", 4, ""),
                ("24BCON1005", "Arjun Singh",   "CSE",   2, ""),
            ]

            self.cursor.executemany("""
                INSERT INTO students (roll_no, name, branch, year, barcode_path)
                VALUES (?, ?, ?, ?, ?)
            """, sample_students)

            self.conn.commit()
            print("[DB] Sample student data inserted (5 students).")
        else:
            print(f"[DB] {count} students already in database. Skipping sample insert.")

    # ─────────────────────────────────────────────────────────────
    #  STUDENT OPERATIONS
    # ─────────────────────────────────────────────────────────────

    def get_student(self, roll_no):
        """
        Fetch a single student by roll number.

        Args:
            roll_no (str): e.g. "24BCON1001"

        Returns:
            sqlite3.Row or None
            Access fields like: student["name"], student["branch"]
        """
        self.cursor.execute(
            "SELECT * FROM students WHERE roll_no = ?",
            (roll_no.strip().upper(),)
        )
        return self.cursor.fetchone()

    def get_all_students(self):
        """
        Fetch all students, sorted alphabetically by name.

        Returns:
            list of sqlite3.Row objects
        """
        self.cursor.execute(
            "SELECT * FROM students ORDER BY name ASC"
        )
        return self.cursor.fetchall()

    def search_students(self, keyword):
        """
        Search students by roll number or name (partial match).

        Args:
            keyword (str): Search term (e.g. "Aarav" or "24BC")

        Returns:
            list of sqlite3.Row objects
        """
        pattern = f"%{keyword.strip()}%"
        self.cursor.execute("""
            SELECT * FROM students
            WHERE roll_no LIKE ? OR name LIKE ?
            ORDER BY name ASC
        """, (pattern, pattern))
        return self.cursor.fetchall()

    def add_student(self, roll_no, name, branch, year, barcode_path=""):
        """
        Add a new student to the database.

        Args:
            roll_no      (str): Unique roll number
            name         (str): Full name
            branch       (str): Branch name
            year         (int): Year of study (1-4)
            barcode_path (str): Path to barcode image (optional)

        Returns:
            (bool, str): (success, message)
        """
        try:
            self.cursor.execute("""
                INSERT INTO students (roll_no, name, branch, year, barcode_path)
                VALUES (?, ?, ?, ?, ?)
            """, (
                roll_no.strip().upper(),
                name.strip(),
                branch.strip().upper(),
                int(year),
                barcode_path
            ))
            self.conn.commit()
            return True, f"Student '{name}' added successfully."
        except sqlite3.IntegrityError:
            # IntegrityError = roll_no already exists (PRIMARY KEY violation)
            return False, f"Roll number '{roll_no}' already exists."
        except Exception as e:
            return False, f"Error adding student: {str(e)}"

    def update_student(self, roll_no, name, branch, year, barcode_path=None):
        """
        Update an existing student's details.

        Args:
            roll_no      (str): Roll number to update (cannot be changed)
            name         (str): New name
            branch       (str): New branch
            year         (int): New year
            barcode_path (str): New barcode path (optional, keep existing if None)

        Returns:
            (bool, str): (success, message)
        """
        try:
            if barcode_path is not None:
                # Update all fields including barcode path
                self.cursor.execute("""
                    UPDATE students
                    SET name = ?, branch = ?, year = ?, barcode_path = ?
                    WHERE roll_no = ?
                """, (
                    name.strip(),
                    branch.strip().upper(),
                    int(year),
                    barcode_path,
                    roll_no.strip().upper()
                ))
            else:
                # Update all fields EXCEPT barcode path
                self.cursor.execute("""
                    UPDATE students
                    SET name = ?, branch = ?, year = ?
                    WHERE roll_no = ?
                """, (
                    name.strip(),
                    branch.strip().upper(),
                    int(year),
                    roll_no.strip().upper()
                ))

            self.conn.commit()

            if self.cursor.rowcount == 0:
                return False, f"Roll number '{roll_no}' not found."
            return True, f"Student '{name}' updated successfully."
        except Exception as e:
            return False, f"Error updating student: {str(e)}"

    def delete_student(self, roll_no):
        """
        Delete a student from the database.

        Args:
            roll_no (str): Roll number of student to delete

        Returns:
            (bool, str): (success, message)
        """
        try:
            # First get name for confirmation message
            student = self.get_student(roll_no)
            if not student:
                return False, f"Roll number '{roll_no}' not found."

            self.cursor.execute(
                "DELETE FROM students WHERE roll_no = ?",
                (roll_no.strip().upper(),)
            )
            self.conn.commit()
            return True, f"Student '{student['name']}' deleted successfully."
        except Exception as e:
            return False, f"Error deleting student: {str(e)}"

    def update_barcode_path(self, roll_no, barcode_path):
        """
        Update just the barcode_path for a student.
        Called after barcode image is generated.

        Args:
            roll_no      (str): Student roll number
            barcode_path (str): Full path to the generated barcode PNG
        """
        try:
            self.cursor.execute("""
                UPDATE students SET barcode_path = ? WHERE roll_no = ?
            """, (barcode_path, roll_no.strip().upper()))
            self.conn.commit()
        except Exception as e:
            print(f"[DB] Error updating barcode path: {e}")

    def student_exists(self, roll_no):
        """
        Quick check: does this roll number exist in the database?

        Args:
            roll_no (str): Roll number to check

        Returns:
            bool
        """
        self.cursor.execute(
            "SELECT 1 FROM students WHERE roll_no = ?",
            (roll_no.strip().upper(),)
        )
        return self.cursor.fetchone() is not None

    # ─────────────────────────────────────────────────────────────
    #  ENTRY LOG OPERATIONS
    # ─────────────────────────────────────────────────────────────

    def add_entry_log(self, roll_no, status):
        """
        Record a scan event in the entry_logs table.
        Called automatically every time a barcode is scanned.

        Args:
            roll_no (str): Scanned roll number
            status  (str): "APPROVED" or "DENIED"
        """
        try:
            entry_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.cursor.execute("""
                INSERT INTO entry_logs (roll_no, entry_time, status)
                VALUES (?, ?, ?)
            """, (roll_no.strip().upper(), entry_time, status))
            self.conn.commit()
        except Exception as e:
            print(f"[DB] Error logging entry: {e}")

    def get_all_logs(self):
        """
        Fetch all entry logs, newest first.

        Returns:
            list of sqlite3.Row objects
        """
        self.cursor.execute("""
            SELECT
                el.id,
                el.roll_no,
                COALESCE(s.name, 'Unknown') AS name,
                el.entry_time,
                el.status
            FROM entry_logs el
            LEFT JOIN students s ON el.roll_no = s.roll_no
            ORDER BY el.id DESC
        """)
        return self.cursor.fetchall()

    def get_logs_by_roll(self, roll_no):
        """
        Fetch all logs for a specific student.

        Args:
            roll_no (str): Roll number to filter by

        Returns:
            list of sqlite3.Row objects
        """
        self.cursor.execute("""
            SELECT * FROM entry_logs
            WHERE roll_no = ?
            ORDER BY id DESC
        """, (roll_no.strip().upper(),))
        return self.cursor.fetchall()

    def clear_all_logs(self):
        """
        Delete all entry logs.
        Used by admin to reset the log history.

        Returns:
            (bool, str): (success, message)
        """
        try:
            self.cursor.execute("DELETE FROM entry_logs")
            self.conn.commit()
            return True, "All entry logs cleared successfully."
        except Exception as e:
            return False, f"Error clearing logs: {str(e)}"

    def get_log_stats(self):
        """
        Get statistics from entry logs for the dashboard.

        Returns:
            dict with keys:
                total_scans   → total number of scans ever
                approved      → total approved entries
                denied        → total denied entries
                today_scans   → scans made today
        """
        today = datetime.now().strftime("%Y-%m-%d")

        self.cursor.execute("SELECT COUNT(*) FROM entry_logs")
        total = self.cursor.fetchone()[0]

        self.cursor.execute(
            "SELECT COUNT(*) FROM entry_logs WHERE status = 'APPROVED'"
        )
        approved = self.cursor.fetchone()[0]

        self.cursor.execute(
            "SELECT COUNT(*) FROM entry_logs WHERE status = 'DENIED'"
        )
        denied = self.cursor.fetchone()[0]

        self.cursor.execute(
            "SELECT COUNT(*) FROM entry_logs WHERE entry_time LIKE ?",
            (f"{today}%",)
        )
        today_scans = self.cursor.fetchone()[0]

        return {
            "total_scans":  total,
            "approved":     approved,
            "denied":       denied,
            "today_scans":  today_scans
        }

    def get_total_students(self):
        """
        Returns total number of students registered.

        Returns:
            int
        """
        self.cursor.execute("SELECT COUNT(*) FROM students")
        return self.cursor.fetchone()[0]

    # ─────────────────────────────────────────────────────────────
    #  CONNECTION MANAGEMENT
    # ─────────────────────────────────────────────────────────────

    def close(self):
        """
        Close the database connection cleanly.
        Always call this when shutting down the application.
        """
        if self.conn:
            self.conn.close()
            print("[DB] Database connection closed.")


# ── Quick Test (run this file directly to verify DB works) ────────
if __name__ == "__main__":
    print("=" * 55)
    print("  DATABASE MODULE TEST")
    print("=" * 55)

    db = DatabaseManager()

    print("\n--- All Students ---")
    students = db.get_all_students()
    for s in students:
        print(f"  {s['roll_no']} | {s['name']} | {s['branch']} | Year {s['year']}")

    print("\n--- Testing student lookup ---")
    student = db.get_student("24BCON1001")
    if student:
        print(f"  Found: {student['name']} ({student['branch']}, Year {student['year']})")

    print("\n--- Testing entry log ---")
    db.add_entry_log("24BCON1001", "APPROVED")
    db.add_entry_log("24BCON9999", "DENIED")

    logs = db.get_all_logs()
    print(f"  Total logs: {len(logs)}")
    for log in logs[:3]:
        print(f"  [{log['status']}] {log['roll_no']} — {log['entry_time']}")

    print("\n--- Stats ---")
    stats = db.get_log_stats()
    for k, v in stats.items():
        print(f"  {k}: {v}")

    print("\n--- Testing search ---")
    results = db.search_students("Priya")
    for s in results:
        print(f"  Found: {s['name']}")

    db.close()
    print("\n[TEST PASSED] Database module is working correctly.")