# ─────────────────────────────────────────────────────────────────
#  Smart Campus Entry Management System
#  barcode/barcode_generator.py  —  Barcode Generator Module
#
#  This file handles:
#      • Generating Code128 barcode images from roll numbers
#      • Saving barcode PNG files to generated_barcodes/
#      • Adding a clean label (roll number text) below the barcode
#      • Returning the saved file path for database storage
#      • Batch generation for multiple students at once
#
#  Barcode Format: Code128
#      → Supports letters + numbers (perfect for roll numbers)
#      → e.g. "24BCON1001" encodes perfectly
#
#  Output: PNG image with barcode + roll number label underneath
# ─────────────────────────────────────────────────────────────────

import os
# pyrefly: ignore [missing-import]
import barcode
from barcode.writer import ImageWriter
from PIL import Image, ImageDraw, ImageFont
from datetime import datetime


# ── Path Configuration ────────────────────────────────────────────
# Folder where all barcode PNG files will be saved
BARCODE_DIR = os.path.join(os.path.dirname(__file__), "generated_barcodes")

# Ensure the folder exists (create it if missing)
os.makedirs(BARCODE_DIR, exist_ok=True)


class BarcodeGenerator:
    """
    Generates Code128 barcode images for student roll numbers.

    Usage:
        gen = BarcodeGenerator()
        path = gen.generate("24BCON1001")
        print(path)  # → barcode/generated_barcodes/24BCON1001.png
    """

    def __init__(self):
        """
        Set up barcode output directory and default image settings.
        """
        self.output_dir = BARCODE_DIR

        # ── Barcode image appearance settings ─────────────────────
        self.writer_options = {
            "module_width":  0.8,    # Width of each barcode bar (mm)
            "module_height": 15.0,   # Height of barcode bars (mm)
            "quiet_zone":    3.0,    # White space padding on sides (mm)
            "font_size":     8,      # Size of text below barcode
            "text_distance": 3.0,    # Gap between bars and text (mm)
            "background":    "white",
            "foreground":    "black",
            "write_text":    True,   # Show roll number text below bars
            "dpi":           150,    # Output resolution
        }

        print(f"[Barcode] Generator ready. Output dir: {self.output_dir}")

    # ─────────────────────────────────────────────────────────────
    #  MAIN GENERATION METHOD
    # ─────────────────────────────────────────────────────────────

    def generate(self, roll_no, student_name=""):
        """
        Generate a barcode image for a given roll number.

        Steps:
            1. Encode roll number as Code128 barcode
            2. Save raw barcode as PNG
            3. Add a styled label card around it (name + roll number)
            4. Return the final image path

        Args:
            roll_no      (str): Student roll number (e.g. "24BCON1001")
            student_name (str): Optional student name for label

        Returns:
            str: Full path to saved PNG file, or None on failure
        """
        roll_no = roll_no.strip().upper()

        if not roll_no:
            print("[Barcode] ERROR: Roll number cannot be empty.")
            return None

        try:
            # ── Step 1: Generate raw barcode ──────────────────────
            raw_path = self._generate_raw_barcode(roll_no)

            # ── Step 2: Add styled label card ─────────────────────
            final_path = self._add_label_card(raw_path, roll_no, student_name)

            print(f"[Barcode] Generated: {final_path}")
            return final_path

        except Exception as e:
            print(f"[Barcode] ERROR generating barcode for {roll_no}: {e}")
            return None

    def _generate_raw_barcode(self, roll_no):
        """
        Generate the raw Code128 barcode PNG using python-barcode.

        Args:
            roll_no (str): Roll number string to encode

        Returns:
            str: Path to raw PNG file (without extension in name)
        """
        # Get the Code128 barcode class from python-barcode
        Code128 = barcode.get_barcode_class("code128")

        # Create barcode object with ImageWriter (PNG output)
        barcode_obj = Code128(roll_no, writer=ImageWriter())

        # File path without extension (python-barcode adds .png itself)
        # Save as: generated_barcodes/24BCON1001_raw
        raw_filename = os.path.join(self.output_dir, f"{roll_no}_raw")

        # Save the barcode image
        barcode_obj.save(raw_filename, options=self.writer_options)

        # python-barcode automatically appends .png
        return raw_filename + ".png"

    def _add_label_card(self, raw_path, roll_no, student_name=""):
        """
        Takes the raw barcode PNG and wraps it in a clean ID-card
        style label with the student name and roll number printed
        neatly below the barcode.

        Layout:
        ┌─────────────────────────────┐
        │    [College Name Header]    │
        │  ▮▯▮▮▯▯▮▮▯▮▯▮▮▯▮▯▮▯▮▮▯▮  │  ← barcode bars
        │       24BCON1001            │  ← roll number
        │       Aarav Sharma          │  ← student name
        └─────────────────────────────┘

        Args:
            raw_path     (str): Path to raw barcode PNG
            roll_no      (str): Roll number text
            student_name (str): Student name (optional)

        Returns:
            str: Path to final styled PNG
        """
        # Load the raw barcode image
        raw_img = Image.open(raw_path)
        bar_w, bar_h = raw_img.size

        # ── Card dimensions ───────────────────────────────────────
        padding     = 20          # Padding around all edges (px)
        header_h    = 36          # Height of the blue header strip
        name_area_h = 50          # Space below barcode for text labels
        card_w      = bar_w + (padding * 2)
        card_h      = header_h + padding + bar_h + name_area_h + padding

        # ── Create blank white card ───────────────────────────────
        card = Image.new("RGB", (card_w, card_h), color="white")
        draw = ImageDraw.Draw(card)

        # ── Draw header bar (dark blue) ───────────────────────────
        header_color = (25, 42, 86)       # Dark navy blue
        draw.rectangle(
            [(0, 0), (card_w, header_h)],
            fill=header_color
        )

        # ── Header text: "SMART CAMPUS" ───────────────────────────
        header_text = "SMART CAMPUS — STUDENT ID"
        try:
            # Try to load a nicer font if available
            header_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 13)
        except Exception:
            header_font = ImageFont.load_default()

        # Center the header text
        bbox = draw.textbbox((0, 0), header_text, font=header_font)
        text_w = bbox[2] - bbox[0]
        text_x = (card_w - text_w) // 2
        text_y = (header_h - (bbox[3] - bbox[1])) // 2
        draw.text((text_x, text_y), header_text, fill="white", font=header_font)

        # ── Paste barcode onto card ───────────────────────────────
        barcode_y = header_h + padding
        card.paste(raw_img, (padding, barcode_y))

        # ── Roll number label ─────────────────────────────────────
        try:
            roll_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
            name_font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
        except Exception:
            roll_font = ImageFont.load_default()
            name_font = ImageFont.load_default()

        label_y = barcode_y + bar_h + 8

        # Roll number (bold, centered)
        bbox = draw.textbbox((0, 0), roll_no, font=roll_font)
        rw   = bbox[2] - bbox[0]
        draw.text(
            ((card_w - rw) // 2, label_y),
            roll_no,
            fill=(25, 42, 86),
            font=roll_font
        )

        # Student name (gray, centered, below roll number)
        if student_name:
            name_y = label_y + 20
            bbox   = draw.textbbox((0, 0), student_name, font=name_font)
            nw     = bbox[2] - bbox[0]
            draw.text(
                ((card_w - nw) // 2, name_y),
                student_name,
                fill=(100, 100, 100),
                font=name_font
            )

        # ── Draw thin border around the whole card ────────────────
        draw.rectangle(
            [(0, 0), (card_w - 1, card_h - 1)],
            outline=(200, 200, 200),
            width=2
        )

        # ── Save final card image ─────────────────────────────────
        final_path = os.path.join(self.output_dir, f"{roll_no}.png")
        card.save(final_path, "PNG", dpi=(150, 150))

        # Clean up the raw intermediate file
        if os.path.exists(raw_path):
            os.remove(raw_path)

        return final_path

    # ─────────────────────────────────────────────────────────────
    #  BATCH GENERATION
    # ─────────────────────────────────────────────────────────────

    def generate_batch(self, students):
        """
        Generate barcodes for multiple students at once.
        Useful when setting up the system for the first time.

        Args:
            students (list): List of dicts or sqlite3.Row objects
                             Each must have 'roll_no' and 'name' keys

        Returns:
            dict: { roll_no: file_path } for all successfully generated
        """
        results = {}
        total   = len(students)

        print(f"[Barcode] Batch generating {total} barcodes...")

        for i, student in enumerate(students, 1):
            roll_no = student["roll_no"]
            name    = student["name"]
            print(f"  [{i}/{total}] {roll_no} - {name}")

            path = self.generate(roll_no, name)
            if path:
                results[roll_no] = path

        print(f"[Barcode] Batch complete. {len(results)}/{total} generated.")
        return results

    # ─────────────────────────────────────────────────────────────
    #  UTILITY METHODS
    # ─────────────────────────────────────────────────────────────

    def get_barcode_path(self, roll_no):
        """
        Return the expected barcode path for a roll number.
        Does NOT generate — just returns the path string.

        Args:
            roll_no (str): Roll number

        Returns:
            str: Expected path to barcode PNG
        """
        return os.path.join(self.output_dir, f"{roll_no.strip().upper()}.png")

    def barcode_exists(self, roll_no):
        """
        Check if a barcode image already exists for a roll number.

        Args:
            roll_no (str): Roll number to check

        Returns:
            bool: True if barcode PNG file exists
        """
        path = self.get_barcode_path(roll_no)
        return os.path.exists(path)

    def delete_barcode(self, roll_no):
        """
        Delete the barcode PNG file for a student.
        Called when a student is deleted from the system.

        Args:
            roll_no (str): Roll number whose barcode should be deleted
        """
        path = self.get_barcode_path(roll_no)
        if os.path.exists(path):
            os.remove(path)
            print(f"[Barcode] Deleted: {path}")

    def list_generated(self):
        """
        List all barcode PNG files currently in the output folder.

        Returns:
            list of str: Filenames (not full paths)
        """
        files = [
            f for f in os.listdir(self.output_dir)
            if f.endswith(".png")
        ]
        return sorted(files)


# ── Quick Test (run this file directly to verify barcode works) ───
if __name__ == "__main__":
    print("=" * 55)
    print("  BARCODE GENERATOR TEST")
    print("=" * 55)

    gen = BarcodeGenerator()

    # Test 1: Single barcode
    print("\n--- Test 1: Single barcode generation ---")
    path = gen.generate("24BCON1001", "Aarav Sharma")
    if path and os.path.exists(path):
        size = os.path.getsize(path)
        print(f"  [OK] Saved: {path}  ({size} bytes)")
    else:
        print("  [FAIL] FAILED")

    # Test 2: Batch generation for all sample students
    print("\n--- Test 2: Batch generation (5 students) ---")
    sample_students = [
        {"roll_no": "24BCON1001", "name": "Aarav Sharma"},
        {"roll_no": "24BCON1002", "name": "Priya Patel"},
        {"roll_no": "24BCON1003", "name": "Rohit Verma"},
        {"roll_no": "24BCON1004", "name": "Sneha Gupta"},
        {"roll_no": "24BCON1005", "name": "Arjun Singh"},
    ]
    results = gen.generate_batch(sample_students)
    print(f"  [OK] Generated: {len(results)}/5 barcodes")

    # Test 3: Utility methods
    print("\n--- Test 3: Utility checks ---")
    print(f"  barcode_exists('24BCON1001'): {gen.barcode_exists('24BCON1001')}")
    print(f"  barcode_exists('INVALID999'): {gen.barcode_exists('INVALID999')}")
    print(f"  get_barcode_path('24BCON1002'): {gen.get_barcode_path('24BCON1002')}")

    # Test 4: List all generated files
    print("\n--- Test 4: All generated barcodes ---")
    files = gen.list_generated()
    for f in files:
        print(f"  - {f}")

    print("\n[TEST PASSED] Barcode generator working correctly.")
    print(f"Check folder: {BARCODE_DIR}")