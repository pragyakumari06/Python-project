# ─────────────────────────────────────────────────────────────────
#  Smart Campus Entry Management System
#  admin/admin_login.py  —  Admin Login Screen
#
#  This file handles:
#      • Professional dark-themed login UI
#      • Username + password input fields
#      • Show/hide password toggle
#      • Credential validation (with lockout after 3 failed attempts)
#      • Smooth error message display
#      • On success → launches AdminDashboard
#      • Enter key shortcut to submit
#      • Live clock in header
# ─────────────────────────────────────────────────────────────────

import tkinter as tk
from tkinter import ttk
import sys
import os
import datetime

# Add project root so all imports work correctly
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


# ── Admin Credentials ─────────────────────────────────────────────
# Change these to secure values before deployment
ADMIN_CREDENTIALS = {
    "admin":    "admin123",    # Default admin account
    "security": "gate@456",    # Secondary security staff account
}

# Max failed attempts before temporary lockout
MAX_ATTEMPTS   = 3
LOCKOUT_SECONDS = 30

# ── Color palette (matches scanner dark theme) ────────────────────
COLORS = {
    "bg_dark":       "#0f1117",
    "bg_panel":      "#1a1d2e",
    "bg_card":       "#252837",
    "bg_input":      "#1e2130",
    "accent_blue":   "#3b82f6",
    "accent_green":  "#22c55e",
    "accent_red":    "#ef4444",
    "text_primary":  "#f1f5f9",
    "text_secondary":"#94a3b8",
    "text_muted":    "#475569",
    "border":        "#2d3748",
    "border_focus":  "#3b82f6",
}


class AdminLogin:
    """
    Admin login window.

    Layout:
    ┌──────────────────────────────────────┐
    │        Header: logo + clock          │
    ├──────────────────────────────────────┤
    │                                      │
    │    ┌────────────────────────────┐    │
    │    │  🔐  ADMIN PORTAL          │    │
    │    │  Smart Campus System       │    │
    │    │                            │    │
    │    │  Username: [__________]    │    │
    │    │  Password: [__________] 👁 │    │
    │    │                            │    │
    │    │  [   LOGIN TO DASHBOARD  ] │    │
    │    │                            │    │
    │    │  ⚠ Error message here      │    │
    │    └────────────────────────────┘    │
    │                                      │
    └──────────────────────────────────────┘

    Usage:
        root = tk.Tk()
        AdminLogin(root)
        root.mainloop()
    """

    def __init__(self, root, on_close_callback=None):
        """
        Build the login screen.

        Args:
            root               : tk.Tk or tk.Toplevel
            on_close_callback  : Called when window is closed
                                 (so main.py can show home screen again)
        """
        self.root              = root
        self.on_close_callback = on_close_callback

        # Failed attempt tracking
        self.failed_attempts   = 0
        self.locked_until      = None   # datetime when lockout ends

        # ── Window setup ──────────────────────────────────────────
        self._setup_window()

        # ── Build UI sections ─────────────────────────────────────
        self._build_header()
        self._build_login_card()
        self._build_footer()

        # ── Start live clock ──────────────────────────────────────
        self._update_clock()

        # ── Keyboard shortcuts ────────────────────────────────────
        self.root.bind("<Return>", lambda e: self._attempt_login())
        self.root.bind("<Escape>", lambda e: self._on_close())

        # Focus username field on open
        self.root.after(100, lambda: self.username_entry.focus_set())

        # Window close handler
        self.root.protocol("WM_DELETE_WINDOW", self._on_close)

        print("[Login] Admin login window ready.")

    # ─────────────────────────────────────────────────────────────
    #  WINDOW SETUP
    # ─────────────────────────────────────────────────────────────

    def _setup_window(self):
        """Configure window size, title, and position."""
        self.root.title("Admin Login — Smart Campus")
        self.root.configure(bg=COLORS["bg_dark"])
        self.root.resizable(False, False)

        # Fixed size: 520 x 560
        w, h = 520, 560
        sw   = self.root.winfo_screenwidth()
        sh   = self.root.winfo_screenheight()
        x    = (sw - w) // 2
        y    = (sh - h) // 2
        self.root.geometry(f"{w}x{h}+{x}+{y}")

    # ─────────────────────────────────────────────────────────────
    #  HEADER
    # ─────────────────────────────────────────────────────────────

    def _build_header(self):
        """Top header bar with app name and live clock."""
        header = tk.Frame(self.root, bg="#192035", height=54)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(
            header,
            text="🎓  Smart Campus Entry Management",
            bg="#192035", fg=COLORS["text_primary"],
            font=("Segoe UI", 12, "bold")
        ).pack(side="left", padx=18, pady=14)

        self.clock_label = tk.Label(
            header,
            text="",
            bg="#192035", fg=COLORS["text_muted"],
            font=("Segoe UI", 9)
        )
        self.clock_label.pack(side="right", padx=18)

    # ─────────────────────────────────────────────────────────────
    #  LOGIN CARD
    # ─────────────────────────────────────────────────────────────

    def _build_login_card(self):
        """Central login card with all form fields."""
        # Outer centering frame
        center = tk.Frame(self.root, bg=COLORS["bg_dark"])
        center.pack(fill="both", expand=True)

        # Card frame
        card = tk.Frame(
            center,
            bg=COLORS["bg_card"],
            highlightbackground=COLORS["border"],
            highlightthickness=1
        )
        card.place(relx=0.5, rely=0.5, anchor="center", width=400, height=400)

        # ── Card header: icon + title ─────────────────────────────
        tk.Label(
            card,
            text="🔐",
            bg=COLORS["bg_card"], fg=COLORS["accent_blue"],
            font=("Segoe UI", 32)
        ).pack(pady=(28, 0))

        tk.Label(
            card,
            text="ADMIN PORTAL",
            bg=COLORS["bg_card"], fg=COLORS["text_primary"],
            font=("Segoe UI", 16, "bold")
        ).pack()

        tk.Label(
            card,
            text="Smart Campus Entry Management System",
            bg=COLORS["bg_card"], fg=COLORS["text_muted"],
            font=("Segoe UI", 9)
        ).pack(pady=(2, 0))

        # Divider
        tk.Frame(card, bg=COLORS["border"], height=1).pack(
            fill="x", padx=30, pady=18
        )

        # ── Form fields ───────────────────────────────────────────
        form = tk.Frame(card, bg=COLORS["bg_card"])
        form.pack(fill="x", padx=30)

        # Username field
        self._build_field(
            form,
            label="Username",
            icon="👤",
            attr_name="username_entry",
            show_char=None
        )

        tk.Frame(form, bg=COLORS["bg_card"], height=10).pack()

        # Password field (with show/hide toggle)
        self._build_field(
            form,
            label="Password",
            icon="🔑",
            attr_name="password_entry",
            show_char="●",
            has_toggle=True
        )

        # ── Error message label ───────────────────────────────────
        self.error_label = tk.Label(
            card,
            text="",
            bg=COLORS["bg_card"], fg=COLORS["accent_red"],
            font=("Segoe UI", 9),
            wraplength=340
        )
        self.error_label.pack(pady=(10, 0))

        # ── Login button ──────────────────────────────────────────
        self.login_btn = tk.Button(
            card,
            text="LOGIN TO DASHBOARD  →",
            bg=COLORS["accent_blue"], fg="white",
            font=("Segoe UI", 11, "bold"),
            relief="flat", cursor="hand2",
            padx=20, pady=10,
            command=self._attempt_login
        )
        self.login_btn.pack(pady=(12, 0), padx=30, fill="x")

        # Hover effects on the button
        self.login_btn.bind("<Enter>", lambda e: self.login_btn.config(bg="#2563eb"))
        self.login_btn.bind("<Leave>", lambda e: self.login_btn.config(bg=COLORS["accent_blue"]))

    def _build_field(self, parent, label, icon, attr_name,
                     show_char=None, has_toggle=False):
        """
        Build a labelled input field row.

        Args:
            parent     : Parent frame
            label      : Field label text
            icon       : Emoji icon shown left of input
            attr_name  : Attribute name to store Entry widget on self
            show_char  : Character to mask input (None = plain text)
            has_toggle : Whether to add a show/hide password button
        """
        # Label
        tk.Label(
            parent,
            text=label,
            bg=COLORS["bg_card"], fg=COLORS["text_secondary"],
            font=("Segoe UI", 9, "bold"),
            anchor="w"
        ).pack(fill="x")

        # Input row (icon + entry + optional toggle)
        row = tk.Frame(
            parent,
            bg=COLORS["bg_input"],
            highlightbackground=COLORS["border"],
            highlightthickness=1
        )
        row.pack(fill="x", ipady=4)

        # Icon label
        tk.Label(
            row,
            text=icon,
            bg=COLORS["bg_input"], fg=COLORS["text_muted"],
            font=("Segoe UI", 11)
        ).pack(side="left", padx=(10, 4))

        # Entry widget
        entry = tk.Entry(
            row,
            bg=COLORS["bg_input"], fg=COLORS["text_primary"],
            insertbackground=COLORS["text_primary"],
            relief="flat",
            font=("Segoe UI", 11),
            show=show_char or ""
        )
        entry.pack(side="left", fill="x", expand=True, pady=6)
        setattr(self, attr_name, entry)

        # Focus border highlight
        def on_focus_in(e):
            row.config(highlightbackground=COLORS["border_focus"])
        def on_focus_out(e):
            row.config(highlightbackground=COLORS["border"])

        entry.bind("<FocusIn>",  on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

        # Show/hide password toggle button
        if has_toggle:
            self._show_password = False

            def toggle_visibility():
                self._show_password = not self._show_password
                entry.config(show="" if self._show_password else "●")
                toggle_btn.config(text="🙈" if self._show_password else "👁")

            toggle_btn = tk.Button(
                row,
                text="👁",
                bg=COLORS["bg_input"], fg=COLORS["text_muted"],
                relief="flat", cursor="hand2",
                font=("Segoe UI", 11),
                command=toggle_visibility,
                bd=0
            )
            toggle_btn.pack(side="right", padx=8)

    # ─────────────────────────────────────────────────────────────
    #  FOOTER
    # ─────────────────────────────────────────────────────────────

    def _build_footer(self):
        """Bottom footer with hint text."""
        footer = tk.Frame(self.root, bg=COLORS["bg_dark"])
        footer.pack(fill="x", pady=10)

        tk.Label(
            footer,
            text="Default credentials: admin / admin123",
            bg=COLORS["bg_dark"], fg=COLORS["text_muted"],
            font=("Segoe UI", 8)
        ).pack()

        tk.Label(
            footer,
            text="Press Enter to login  •  Esc to go back",
            bg=COLORS["bg_dark"], fg=COLORS["text_muted"],
            font=("Segoe UI", 8)
        ).pack()

    # ─────────────────────────────────────────────────────────────
    #  LOGIN LOGIC
    # ─────────────────────────────────────────────────────────────

    def _attempt_login(self):
        """
        Validate credentials and either login or show error.

        Flow:
            1. Check if account is locked out
            2. Get username + password from fields
            3. Validate against ADMIN_CREDENTIALS dict
            4. On success → open AdminDashboard
            5. On failure → increment counter, show error
            6. After MAX_ATTEMPTS → trigger 30-second lockout
        """
        # ── Check lockout ─────────────────────────────────────────
        if self.locked_until:
            remaining = (self.locked_until - datetime.datetime.now()).seconds
            if datetime.datetime.now() < self.locked_until:
                self._show_error(
                    f"⛔ Too many failed attempts. Try again in {remaining}s."
                )
                return
            else:
                # Lockout expired — reset
                self.locked_until    = None
                self.failed_attempts = 0

        # ── Read inputs ───────────────────────────────────────────
        username = self.username_entry.get().strip()
        password = self.password_entry.get().strip()

        # ── Empty field check ─────────────────────────────────────
        if not username:
            self._show_error("⚠ Please enter your username.")
            self.username_entry.focus_set()
            return

        if not password:
            self._show_error("⚠ Please enter your password.")
            self.password_entry.focus_set()
            return

        # ── Credential check ──────────────────────────────────────
        if username in ADMIN_CREDENTIALS and \
           ADMIN_CREDENTIALS[username] == password:
            # SUCCESS
            print(f"[Login] ✅ Admin logged in: '{username}'")
            self._on_login_success(username)
        else:
            # FAILURE
            self.failed_attempts += 1
            remaining_attempts = MAX_ATTEMPTS - self.failed_attempts

            if self.failed_attempts >= MAX_ATTEMPTS:
                # Trigger lockout
                self.locked_until = (
                    datetime.datetime.now() +
                    datetime.timedelta(seconds=LOCKOUT_SECONDS)
                )
                self._show_error(
                    f"⛔ Account locked for {LOCKOUT_SECONDS} seconds "
                    f"after {MAX_ATTEMPTS} failed attempts."
                )
                self.login_btn.config(state="disabled")
                # Auto-unlock after lockout period
                self.root.after(
                    LOCKOUT_SECONDS * 1000,
                    self._unlock_account
                )
            else:
                self._show_error(
                    f"❌ Invalid username or password. "
                    f"{remaining_attempts} attempt(s) remaining."
                )

            # Shake animation on error
            self._shake_window()

            # Clear password field
            self.password_entry.delete(0, tk.END)
            self.password_entry.focus_set()

            print(f"[Login] ❌ Failed attempt {self.failed_attempts}: '{username}'")

    def _on_login_success(self, username):
        """
        Transition from login screen to admin dashboard.

        Args:
            username (str): Logged-in admin username
        """
        # Clear any error messages
        self._show_error("")

        # Show brief success flash
        self.login_btn.config(
            text="✅  Logging in...",
            bg=COLORS["accent_green"],
            state="disabled"
        )

        # Small delay for visual feedback, then open dashboard
        self.root.after(500, lambda: self._open_dashboard(username))

    def _open_dashboard(self, username):
        """
        Close login window and open the Admin Dashboard.

        Args:
            username (str): Passed to dashboard for display
        """
        # Import here to avoid circular imports at module level
        from admin.admin_dashboard import AdminDashboard

        # Hide this window (don't destroy — dashboard may need it)
        self.root.withdraw()

        # Create new Toplevel for dashboard
        dashboard_win = tk.Toplevel()
        dashboard_win.title("Admin Dashboard")

        def on_dashboard_close():
            """When dashboard closes, show login screen again."""
            self.root.deiconify()
            # Reset login button
            self.login_btn.config(
                text="LOGIN TO DASHBOARD  →",
                bg=COLORS["accent_blue"],
                state="normal"
            )
            # Clear fields for re-login
            self.username_entry.delete(0, tk.END)
            self.password_entry.delete(0, tk.END)
            self.username_entry.focus_set()
            self.failed_attempts = 0

        AdminDashboard(dashboard_win, username=username,
                       on_close_callback=on_dashboard_close)

    # ─────────────────────────────────────────────────────────────
    #  UI HELPERS
    # ─────────────────────────────────────────────────────────────

    def _show_error(self, message):
        """Display an error message below the form."""
        self.error_label.config(text=message)

    def _unlock_account(self):
        """Re-enable login button after lockout expires."""
        self.locked_until    = None
        self.failed_attempts = 0
        self.login_btn.config(
            state="normal",
            text="LOGIN TO DASHBOARD  →",
            bg=COLORS["accent_blue"]
        )
        self._show_error("✅ Account unlocked. You may try again.")

    def _shake_window(self):
        """
        Brief horizontal shake animation on failed login.
        Gives tactile feedback that something went wrong.
        """
        original_x = self.root.winfo_x()
        original_y = self.root.winfo_y()

        offsets = [10, -10, 8, -8, 5, -5, 3, -3, 0]

        def shake(i=0):
            if i < len(offsets):
                self.root.geometry(
                    f"+{original_x + offsets[i]}+{original_y}"
                )
                self.root.after(30, lambda: shake(i + 1))

        shake()

    def _update_clock(self):
        """Update the live clock in the header every second."""
        now      = datetime.datetime.now()
        time_str = now.strftime("%d %b %Y  %I:%M:%S %p")
        self.clock_label.config(text=time_str)
        self.root.after(1000, self._update_clock)

    # ─────────────────────────────────────────────────────────────
    #  WINDOW CLOSE
    # ─────────────────────────────────────────────────────────────

    def _on_close(self):
        """Handle window close — notify main.py via callback."""
        print("[Login] Login window closed.")
        if self.on_close_callback:
            self.on_close_callback()
        self.root.destroy()


# ── Standalone launcher ───────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    AdminLogin(root)
    root.mainloop()