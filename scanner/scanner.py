# ─────────────────────────────────────────────────────────────────
#  Smart Campus Entry Management System
#  scanner/scanner.py  —  Main Scanner Application
#
#  This file connects:
#      • webcam.py  → Barcode scanning engine
#      • db.py      → Database verification
#
#  Workflow:
#      Open Webcam
#          ↓
#      Scan Barcode
#          ↓
#      Verify Student
#          ↓
#      APPROVED / DENIED
#          ↓
#      Save Entry Log
# ─────────────────────────────────────────────────────────────────

import sys
import os
import time
import cv2

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from webcam import WebcamHandler
from Db import DatabaseManager

class ScannerSystem:
    """
    Main scanner application controller.
    """

    def __init__(self):
        print("=" * 60)
        print("   SMART CAMPUS ENTRY MANAGEMENT SYSTEM")
        print("=" * 60)

        # Initialize database
        self.db = DatabaseManager()

        # Initialize webcam scanner
        self.cam = WebcamHandler()

        # Prevent repeated scans
        self.last_scan = None
        self.last_scan_time = 0

    # ─────────────────────────────────────────────────────────────
    #  MAIN APPLICATION LOOP
    # ─────────────────────────────────────────────────────────────

    def start(self):
        """
        Start the scanner system.
        """

        # Start webcam
        if not self.cam.start():
            print("[ERROR] Failed to start webcam.")
            return

        print("\n[INFO] Scanner started successfully.")
        print("[INFO] Show barcode to webcam.")
        print("[INFO] Press 'Q' to quit.\n")

        try:
            while True:

                # Get latest camera frame
                frame = self.cam.get_frame()

                # Show frame if available
                if frame is not None:
                    cv2.imshow("Smart Campus Scanner", frame)

                # Get scanned barcode
                roll_no = self.cam.get_scan_result()

                if roll_no:
                    self.process_scan(roll_no)

                # Exit on Q key
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break

        except KeyboardInterrupt:
            print("\n[INFO] Scanner interrupted.")

        finally:
            self.shutdown()

    # ─────────────────────────────────────────────────────────────
    #  PROCESS BARCODE SCAN
    # ─────────────────────────────────────────────────────────────

    def process_scan(self, roll_no):
        """
        Process scanned barcode.
        """

        current_time = time.time()

        # Prevent duplicate scans within 3 seconds
        if (
            self.last_scan == roll_no and
            current_time - self.last_scan_time < 3
        ):
            return

        self.last_scan = roll_no
        self.last_scan_time = current_time

        print("\n" + "=" * 50)
        print(f"[SCAN DETECTED] {roll_no}")

        # Search student in database
        student = self.db.get_student(roll_no)

        if student:
            self.access_approved(student)
        else:
            self.access_denied(roll_no)

    # ─────────────────────────────────────────────────────────────
    #  ACCESS APPROVED
    # ─────────────────────────────────────────────────────────────

    def access_approved(self, student):
        """
        Handle approved access.
        """

        print("\n✅ ACCESS APPROVED")
        print("-" * 30)

        print(f"Name    : {student['name']}")
        print(f"Roll No : {student['roll_no']}")
        print(f"Branch  : {student['branch']}")
        print(f"Year    : {student['year']}")

        print("-" * 30)

        # Save log
        self.db.add_entry_log(
            student["roll_no"],
            "APPROVED"
        )

    # ─────────────────────────────────────────────────────────────
    #  ACCESS DENIED
    # ─────────────────────────────────────────────────────────────

    def access_denied(self, roll_no):
        """
        Handle denied access.
        """

        print("\n❌ ACCESS DENIED")
        print("-" * 30)
        print(f"Unknown Roll Number: {roll_no}")
        print("-" * 30)

        # Save denied log
        self.db.add_entry_log(
            roll_no,
            "DENIED"
        )

    # ─────────────────────────────────────────────────────────────
    #  CLEAN SHUTDOWN
    # ─────────────────────────────────────────────────────────────

    def shutdown(self):
        """
        Release resources cleanly.
        """

        print("\n[INFO] Shutting down scanner...")

        self.cam.stop()
        self.db.close()

        cv2.destroyAllWindows()

        print("[INFO] Scanner closed successfully.")


# ─────────────────────────────────────────────────────────────────
#  RUN APPLICATION
# ─────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    app = ScannerSystem()
    app.start()