# 🎓 Smart Campus Entry Management System

A Python-based barcode ID card scanner system for college campus entry management.
Built using OpenCV, Tkinter, Pyzbar, and SQLite.

---

## 📁 Project Structure

```
smart_campus_system/
│
├── main.py                         ← Entry point (run this)
│
├── database/
│   ├── __init__.py
│   ├── db.py                       ← Database connection + all queries
│   └── campus.db                   ← SQLite database (auto-created on first run)
│
├── scanner/
│   ├── __init__.py
│   ├── scanner.py                  ← Scanner UI + verification logic
│   └── webcam.py                   ← Webcam feed handler
│
├── admin/
│   ├── __init__.py
│   ├── admin_login.py              ← Admin login screen
│   ├── admin_dashboard.py          ← Main admin dashboard
│   └── student_manager.py          ← Add/Edit/Delete/Search students
│
├── barcode/
│   ├── __init__.py
│   ├── barcode_generator.py        ← Generates barcode PNG from roll number
│   └── generated_barcodes/         ← All barcode images saved here
│
├── assets/
│   ├── success.wav                 ← (Optional) Sound on approved entry
│   ├── denied.wav                  ← (Optional) Sound on denied entry
│   └── logo.png                    ← (Optional) College logo
│
├── utils/
│   ├── __init__.py
│   ├── helpers.py                  ← Shared utility functions
│   └── validation.py               ← Input validation functions
│
├── requirements.txt                ← All pip dependencies
└── README.md                       ← You are here
```

---

## ⚙️ Technologies Used

| Technology      | Purpose                          |
|-----------------|----------------------------------|
| Python 3.8+     | Core programming language        |
| Tkinter + ttk   | GUI framework                    |
| OpenCV          | Webcam access and video feed     |
| Pyzbar          | Barcode detection & decoding     |
| python-barcode  | Barcode image generation         |
| Pillow (PIL)    | Image processing for Tkinter     |
| SQLite3         | Lightweight embedded database    |

---

## 🚀 Setup Instructions

### Step 1: Make sure Python is installed
```bash
python --version   # Should be 3.8 or higher
```

### Step 2: Clone or download the project
Place the `smart_campus_system/` folder anywhere on your computer.

### Step 3: Install dependencies

Navigate into the project folder and run:
```bash
cd smart_campus_system
pip install -r requirements.txt
```

> **Windows users:** If `pyzbar` gives an error, install the Visual C++ Redistributable:
> https://aka.ms/vs/17/release/vc_redist.x64.exe

> **Linux users:** You may need:
> ```bash
> sudo apt-get install libzbar0
> ```

> **Mac users:** You may need:
> ```bash
> brew install zbar
> ```

### Step 4: Run the project
```bash
python main.py
```

The database (`campus.db`) is created automatically on first launch.

---

## 🖥️ How to Use

### Scanner (Main Screen)
1. Run `main.py`
2. Click **"Open Scanner"**
3. Hold student ID card barcode in front of the webcam
4. System will show:
   - ✅ **ACCESS APPROVED** (green) — with student details
   - ❌ **ACCESS DENIED** (red) — if roll number not found

### Admin Portal
1. From the main screen, click **"Admin Portal"**
2. Login with:
   - **Username:** `admin`
   - **Password:** `admin123`
3. You can:
   - ➕ Add new students
   - ✏️ Edit student details
   - 🗑️ Delete students
   - 🔍 Search students
   - 📊 View entry logs
   - 📥 Export student list to CSV
   - 🏷️ Generate barcodes for students

---

## 🗄️ Database Design

### `students` table
| Column        | Type    | Description                    |
|---------------|---------|--------------------------------|
| roll_no       | TEXT    | Primary key (e.g. 24BCON1094) |
| name          | TEXT    | Student full name              |
| branch        | TEXT    | Branch (CSE, ECE, etc.)        |
| year          | INTEGER | Year of study (1–4)            |
| barcode_path  | TEXT    | Path to generated barcode PNG  |

### `entry_logs` table
| Column      | Type    | Description                          |
|-------------|---------|--------------------------------------|
| id          | INTEGER | Auto-increment primary key           |
| roll_no     | TEXT    | Student roll number                  |
| entry_time  | TEXT    | Timestamp of scan                    |
| status      | TEXT    | "APPROVED" or "DENIED"               |

---

## 🔐 Admin Credentials (Default)

| Field    | Value      |
|----------|------------|
| Username | `admin`    |
| Password | `admin123` |

> You can change these inside `admin/admin_login.py`

---

## 🧪 Sample Students (Pre-loaded)

These students are added automatically when the database is first created:

| Roll No     | Name             | Branch | Year |
|-------------|------------------|--------|------|
| 24BCON1001  | Aarav Sharma     | CSE    | 2    |
| 24BCON1002  | Priya Patel      | ECE    | 1    |
| 24BCON1003  | Rohit Verma      | MECH   | 3    |
| 24BCON1004  | Sneha Gupta      | CIVIL  | 4    |
| 24BCON1005  | Arjun Singh      | CSE    | 2    |

---

## 🔮 Future Improvements

- Face recognition integration alongside barcode scanning
- RFID card support
- Cloud database (Firebase / PostgreSQL)
- Attendance management and reports
- Gate automation via Raspberry Pi GPIO
- Mobile app for admin portal
- Email/SMS alerts on access events
- Multi-campus support

---

## 👨‍💻 Developed For

**College Major Project** — Python-based Campus Security Automation  
*Beginner-friendly, portfolio-ready, practically demonstrable.*

---

## 📄 License

This project is for educational use only.