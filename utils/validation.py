# ─────────────────────────────────────────────────────────────────
#  Smart Campus Entry Management System
#  utils/validation.py  —  Input Validation Functions
#
#  All form inputs (add student / edit student) are validated
#  through these functions before touching the database.
#
#  Each function returns: (is_valid: bool, error_message: str)
#  If valid → ("", "") ; If invalid → (False, "Reason text")
# ─────────────────────────────────────────────────────────────────

import re


def validate_roll_no(roll_no):
    """
    Validate a student roll number.

    Rules:
        - Cannot be empty
        - Must be 4–20 characters long
        - Only letters and digits allowed (no spaces or symbols)
        - Automatically uppercased before saving

    Args:
        roll_no (str): Input roll number

    Returns:
        (bool, str): (True, "") if valid, (False, reason) if not
    """
    roll_no = roll_no.strip()

    if not roll_no:
        return False, "Roll number cannot be empty."

    if len(roll_no) < 4:
        return False, "Roll number must be at least 4 characters."

    if len(roll_no) > 20:
        return False, "Roll number cannot exceed 20 characters."

    if not re.match(r"^[A-Za-z0-9]+$", roll_no):
        return False, "Roll number can only contain letters and numbers (no spaces or symbols)."

    return True, ""


def validate_name(name):
    """
    Validate a student full name.

    Rules:
        - Cannot be empty
        - Must be 2–60 characters
        - Only letters, spaces, dots, and hyphens allowed
          (e.g. "Aarav Sharma", "S. Kumar", "Mary-Anne")

    Args:
        name (str): Input name

    Returns:
        (bool, str): (True, "") or (False, reason)
    """
    name = name.strip()

    if not name:
        return False, "Name cannot be empty."

    if len(name) < 2:
        return False, "Name must be at least 2 characters."

    if len(name) > 60:
        return False, "Name cannot exceed 60 characters."

    if not re.match(r"^[A-Za-z\s.\-]+$", name):
        return False, "Name can only contain letters, spaces, dots, and hyphens."

    return True, ""


def validate_branch(branch):
    """
    Validate branch name.

    Rules:
        - Cannot be empty
        - 2–30 characters
        - Letters, digits, spaces allowed
          (e.g. "CSE", "ECE", "MECH", "CIVIL", "IT", "AIDS")

    Args:
        branch (str): Input branch

    Returns:
        (bool, str): (True, "") or (False, reason)
    """
    branch = branch.strip()

    if not branch:
        return False, "Branch cannot be empty."

    if len(branch) < 2:
        return False, "Branch must be at least 2 characters."

    if len(branch) > 30:
        return False, "Branch name too long (max 30 characters)."

    if not re.match(r"^[A-Za-z0-9\s]+$", branch):
        return False, "Branch can only contain letters, numbers, and spaces."

    return True, ""


def validate_year(year):
    """
    Validate year of study.

    Rules:
        - Cannot be empty
        - Must be a number: 1, 2, 3, or 4

    Args:
        year (str or int): Input year

    Returns:
        (bool, str): (True, "") or (False, reason)
    """
    year_str = str(year).strip()

    if not year_str:
        return False, "Year cannot be empty."

    try:
        year_int = int(year_str)
    except ValueError:
        return False, "Year must be a number (1, 2, 3, or 4)."

    if year_int not in [1, 2, 3, 4]:
        return False, "Year must be 1, 2, 3, or 4."

    return True, ""


def validate_student_form(roll_no, name, branch, year):
    """
    Validate all student form fields at once.

    Args:
        roll_no (str): Roll number input
        name    (str): Name input
        branch  (str): Branch input
        year    (str): Year input

    Returns:
        (bool, str): (True, "") if ALL valid, (False, first_error) if any fail
    """
    checks = [
        validate_roll_no(roll_no),
        validate_name(name),
        validate_branch(branch),
        validate_year(year),
    ]

    for is_valid, message in checks:
        if not is_valid:
            return False, message

    return True, ""