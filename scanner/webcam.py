# ─────────────────────────────────────────────────────────────────
#  Smart Campus Entry Management System
#  scanner/webcam.py  —  Webcam Feed & Barcode Detection Engine
#
#  This file handles:
#      • Opening the laptop webcam via OpenCV
#      • Capturing frames in real-time
#      • Scanning each frame for barcodes using pyzbar
#      • Drawing a green rectangle around detected barcodes
#      • Returning decoded roll numbers to the scanner UI
#      • Releasing the camera cleanly on exit
#
#  This is a LOW-LEVEL module — it only handles the camera.
#  It does NOT touch the database or show any UI windows.
#  The scanner.py file uses this to get frames + decoded data.
# ─────────────────────────────────────────────────────────────────

import cv2
import zxingcpp
import threading
import time


class WebcamHandler:
    """
    Manages the webcam stream and barcode detection.

    How it works:
        • A background thread continuously reads frames from the camera
        • Each frame is scanned for barcodes using pyzbar
        • The latest frame (with bounding box drawn) is stored
        • The scanner UI reads this frame 20 times per second to display it
        • When a barcode is found, its decoded text is stored separately

    Usage:
        cam = WebcamHandler()
        cam.start()

        while True:
            frame = cam.get_frame()       # Get latest camera frame
            result = cam.get_scan_result()# Get decoded barcode (or None)
            ...

        cam.stop()
    """

    def __init__(self, camera_index=0):
        """
        Initialize webcam handler.

        Args:
            camera_index (int): Camera device index.
                                0 = default laptop webcam
                                1 = external/USB webcam
        """
        self.camera_index = camera_index
        self.cap          = None          # OpenCV VideoCapture object

        # Latest processed frame (numpy array) — read by scanner UI
        self._frame       = None

        # Latest decoded barcode text (roll number string or None)
        self._scan_result = None

        # Threading controls
        self._running     = False
        self._thread      = None
        self._lock        = threading.Lock()  # Prevent race conditions

        # Track last detection time (for FPS display)
        self._last_detect_time = 0

    # ─────────────────────────────────────────────────────────────
    #  START / STOP
    # ─────────────────────────────────────────────────────────────

    def start(self):
        """
        Open the webcam and start the background capture thread.

        Returns:
            bool: True if camera opened successfully, False otherwise
        """
        self.cap = cv2.VideoCapture(self.camera_index)

        if not self.cap.isOpened():
            print(f"[Webcam] ERROR: Cannot open camera (index {self.camera_index})")
            return False

        # Set resolution to 640x480 for performance
        self.cap.set(cv2.CAP_PROP_FRAME_WIDTH,  640)
        self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

        self._running = True
        self._thread  = threading.Thread(target=self._capture_loop, daemon=True)
        self._thread.start()

        print(f"[Webcam] Camera started (index {self.camera_index}, 640x480)")
        return True

    def stop(self):
        """
        Stop the capture thread and release the camera.
        Always call this when closing the scanner window.
        """
        self._running = False

        # Wait for thread to finish (max 2 seconds)
        if self._thread and self._thread.is_alive():
            self._thread.join(timeout=2)

        # Release camera hardware
        if self.cap and self.cap.isOpened():
            self.cap.release()
            print("[Webcam] Camera released.")

    # ─────────────────────────────────────────────────────────────
    #  BACKGROUND CAPTURE LOOP (runs in separate thread)
    # ─────────────────────────────────────────────────────────────

    def _capture_loop(self):
        """
        Continuously captures frames from the webcam.
        Runs in a background thread — do NOT call directly.

        Each iteration:
            1. Read a frame from the camera
            2. Scan it for barcodes
            3. Draw boxes around any found barcodes
            4. Store the processed frame and any decoded result
        """
        while self._running:
            ret, frame = self.cap.read()

            if not ret:
                # Failed to read frame — camera may have disconnected
                print("[Webcam] WARNING: Failed to read frame.")
                time.sleep(0.1)
                continue

            # Flip horizontally (mirror effect — feels more natural)
            frame = cv2.flip(frame, 1)

            # Scan for barcodes in this frame
            decoded_text, frame = self._detect_barcodes(frame)

            # Draw a scan guide line in the center of the frame
            frame = self._draw_scan_guide(frame)

            # Thread-safe update of shared state
            with self._lock:
                self._frame = frame
                if decoded_text:
                    self._scan_result = decoded_text
                    self._last_detect_time = time.time()

            # Small sleep to avoid maxing out the CPU
            time.sleep(0.03)  # ~30 FPS capture rate

    # ─────────────────────────────────────────────────────────────
    #  BARCODE DETECTION
    # ─────────────────────────────────────────────────────────────

    def _detect_barcodes(self, frame):
        """
        Scan a single frame for barcodes using pyzbar.

        Steps:
            1. Convert frame to grayscale (pyzbar works better on grayscale)
            2. Run pyzbar.decode() to find all barcodes in frame
            3. For each found barcode:
               - Draw a green rectangle around it
               - Show the decoded text above the rectangle
            4. Return the first decoded text found

        Args:
            frame: OpenCV BGR frame (numpy array)

        Returns:
            tuple: (decoded_text or None, annotated_frame)
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        # zxingcpp.read_barcodes finds all barcodes in the image
        barcodes = zxingcpp.read_barcodes(gray)

        decoded_text = None

        for barcode_obj in barcodes:
            if not barcode_obj.valid:
                continue

            # ── Extract bounding box ──────────────────────────────
            p1 = barcode_obj.position.top_left
            p2 = barcode_obj.position.bottom_right
            x = p1.x
            y = p1.y
            w = p2.x - p1.x
            h = p2.y - p1.y

            # ── Decode the barcode data ───────────────────────────
            raw_data = barcode_obj.text.strip()

            if raw_data:
                decoded_text = raw_data

                # ── Draw rectangle around barcode ─────────────────
                # Green box (0, 255, 0) with 2px thickness
                cv2.rectangle(
                    frame,
                    (x, y),
                    (x + w, y + h),
                    (0, 255, 0),   # Green
                    2
                )

                # ── Draw label above the rectangle ────────────────
                label = f"Roll: {raw_data}"
                label_y = y - 12 if y - 12 > 12 else y + h + 20

                # Black background pill for the label text
                (tw, th), _ = cv2.getTextSize(
                    label, cv2.FONT_HERSHEY_SIMPLEX, 0.6, 2
                )
                cv2.rectangle(
                    frame,
                    (x, label_y - th - 6),
                    (x + tw + 6, label_y + 2),
                    (0, 0, 0),     # Black background
                    -1             # Filled
                )

                # White text on black background
                cv2.putText(
                    frame, label,
                    (x + 3, label_y - 2),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    0.6,
                    (0, 255, 0),   # Green text
                    2
                )

                # ── Draw corner accents on rectangle ─────────────
                # Small yellow L-shapes at each corner for style
                corner_len = 15
                color = (0, 255, 255)   # Yellow
                thickness = 3

                # Top-left
                cv2.line(frame, (x, y), (x + corner_len, y), color, thickness)
                cv2.line(frame, (x, y), (x, y + corner_len), color, thickness)
                # Top-right
                cv2.line(frame, (x + w, y), (x + w - corner_len, y), color, thickness)
                cv2.line(frame, (x + w, y), (x + w, y + corner_len), color, thickness)
                # Bottom-left
                cv2.line(frame, (x, y + h), (x + corner_len, y + h), color, thickness)
                cv2.line(frame, (x, y + h), (x, y + h - corner_len), color, thickness)
                # Bottom-right
                cv2.line(frame, (x + w, y + h), (x + w - corner_len, y + h), color, thickness)
                cv2.line(frame, (x + w, y + h), (x + w, y + h - corner_len), color, thickness)

        return decoded_text, frame

    def _draw_scan_guide(self, frame):
        """
        Draw a subtle scan guide overlay on the frame.
        Helps the user know where to position the ID card.

        Draws:
            - A dashed center rectangle (the "scan zone")
            - "Align barcode here" hint text

        Args:
            frame: OpenCV BGR frame

        Returns:
            Annotated frame
        """
        h, w = frame.shape[:2]

        # Center rectangle: 60% wide, 40% tall
        rx1 = int(w * 0.20)
        ry1 = int(h * 0.30)
        rx2 = int(w * 0.80)
        ry2 = int(h * 0.70)

        # Draw dashed rectangle using short line segments
        dash_len = 12
        gap_len  = 8
        color    = (200, 200, 200)  # Light gray
        thick    = 1

        # Top edge
        x = rx1
        while x < rx2:
            cv2.line(frame, (x, ry1), (min(x + dash_len, rx2), ry1), color, thick)
            x += dash_len + gap_len

        # Bottom edge
        x = rx1
        while x < rx2:
            cv2.line(frame, (x, ry2), (min(x + dash_len, rx2), ry2), color, thick)
            x += dash_len + gap_len

        # Left edge
        y = ry1
        while y < ry2:
            cv2.line(frame, (rx1, y), (rx1, min(y + dash_len, ry2)), color, thick)
            y += dash_len + gap_len

        # Right edge
        y = ry1
        while y < ry2:
            cv2.line(frame, (rx2, y), (rx2, min(y + dash_len, ry2)), color, thick)
            y += dash_len + gap_len

        # Hint text at the bottom
        hint = "Align barcode within the box"
        cv2.putText(
            frame, hint,
            (rx1, ry2 + 22),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (180, 180, 180),
            1
        )

        return frame

    # ─────────────────────────────────────────────────────────────
    #  PUBLIC GETTERS  (called by scanner UI)
    # ─────────────────────────────────────────────────────────────

    def get_frame(self):
        """
        Get the latest processed camera frame.

        Returns:
            numpy array (BGR frame) or None if no frame yet
        """
        with self._lock:
            return self._frame.copy() if self._frame is not None else None

    def get_scan_result(self):
        """
        Get the latest decoded barcode text and clear it.
        Returns None if nothing was scanned since last call.

        Returns:
            str or None: Decoded roll number, or None
        """
        with self._lock:
            result = self._scan_result
            self._scan_result = None   # Clear after reading (consume once)
            return result

    def is_running(self):
        """
        Check if the webcam is currently active.

        Returns:
            bool
        """
        return self._running

    def get_available_cameras(self):
        """
        Scan for available camera devices (indices 0–4).
        Useful for camera selection feature.

        Returns:
            list of int: Available camera indices
        """
        available = []
        for i in range(5):
            test_cap = cv2.VideoCapture(i)
            if test_cap.isOpened():
                available.append(i)
                test_cap.release()
        return available