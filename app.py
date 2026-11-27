"""
FRONT END of the Student Management System - Sheth C.N. English Medium School.

Python + Tkinter GUI. All data goes through database.py (the back end).
Charts are drawn with Matplotlib and shown inside the window.

Run:  python app.py        Login: admin / admin123
"""
import os
import re
import shutil
import tkinter as tk
from datetime import date, datetime
from tkinter import filedialog, messagebox, ttk

import matplotlib
matplotlib.use("TkAgg")
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

import database as db
from PIL import Image, ImageTk

SCHOOL = "Sheth C.N. English Medium School"
APP = "Student Management System"

# colours
SIDEBAR = "#1e293b"
SIDEBAR_HOVER = "#334155"
ACCENT = "#2563eb"
BG = "#f1f5f9"
CARD = "#ffffff"
TEXT = "#0f172a"
MUTED = "#64748b"
GREEN, RED, AMBER = "#16a34a", "#dc2626", "#d97706"
CHART = ["#2563eb", "#16a34a", "#d97706", "#dc2626", "#7c3aed", "#0891b2", "#db2777"]


LOGO_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets", "logo.jpg")


def logo_image(width):
    """School logo resized to `width` pixels, or None if the file is missing."""
    try:
        im = Image.open(LOGO_FILE).convert("RGB")
    except OSError:
        return None
    return ImageTk.PhotoImage(im.resize((width, round(im.height * width / im.width)), Image.LANCZOS))


def set_window_icon(win):
    """Use the logo (padded to a square) as the window and taskbar icon."""
    try:
        im = Image.open(LOGO_FILE).convert("RGB")
    except OSError:
        return
    side = max(im.size)
    square = Image.new("RGB", (side, side), "white")
    square.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    win._icon = ImageTk.PhotoImage(square.resize((64, 64), Image.LANCZOS))
    win.iconphoto(True, win._icon)


def setup_style(root):
    s = ttk.Style(root)
    s.theme_use("clam")
    s.configure(".", font=("Segoe UI", 10), background=BG, foreground=TEXT)
    s.configure("Card.TFrame", background=CARD)
    s.configure("TLabel", background=BG)
    s.configure("Card.TLabel", background=CARD)
    s.configure("H1.TLabel", font=("Segoe UI Semibold", 18), background=BG)
    s.configure("H2.TLabel", font=("Segoe UI Semibold", 12), background=CARD)
    s.configure("Muted.TLabel", foreground=MUTED, background=CARD)
    s.configure("TButton", padding=(12, 6))
    s.configure("Accent.TButton", background=ACCENT, foreground="white", borderwidth=0)
    s.map("Accent.TButton", background=[("active", "#1d4ed8")])
    s.configure("Danger.TButton", background=RED, foreground="white", borderwidth=0)
    s.map("Danger.TButton", background=[("active", "#b91c1c")])
    s.configure("Treeview", rowheight=26, font=("Segoe UI", 10), fieldbackground=CARD)
    s.configure("Treeview.Heading", font=("Segoe UI Semibold", 10), background="#e2e8f0")
    s.configure("TLabelframe", background=CARD)
    s.configure("TLabelframe.Label", background=CARD, font=("Segoe UI Semibold", 10))


def make_tree(parent, columns, widths, height=15):
    frame = ttk.Frame(parent, style="Card.TFrame")
    tree = ttk.Treeview(frame, columns=columns, show="headings", height=height)
    for c, w in zip(columns, widths):
        tree.heading(c, text=c)
        tree.column(c, width=w, anchor="w" if w > 90 else "center")
    sb = ttk.Scrollbar(frame, orient="vertical", command=tree.yview)
    tree.configure(yscrollcommand=sb.set)
    tree.pack(side="left", fill="both", expand=True)
    sb.pack(side="right", fill="y")
    tree.tag_configure("odd", background="#f8fafc")
    return frame, tree


def fill_tree(tree, rows):
    tree.delete(*tree.get_children())
    for i, (iid, values) in enumerate(rows):
        tree.insert("", "end", iid=str(iid), values=values, tags=("odd",) if i % 2 else ())


def valid_date(s):
    try:
        datetime.strptime(s, "%Y-%m-%d")
        return True
    except ValueError:
        return False


def student_choices():
    return [f"{s['adm_no']} - {s['name']} ({s['class']}-{s['section']})" for s in db.search_students()]


def csv_add(parent):
    """Ask for a CSV file and add every valid student in it. Returns True if anything changed."""
    path = filedialog.askopenfilename(parent=parent, title="CSV of students to ADD",
                                      filetypes=[("CSV", "*.csv")])
    if not path:
        return False
    try:
        added, skipped, problems = db.import_students_csv(path)
    except Exception as e:
        messagebox.showerror("Add via CSV", f"Could not read the file:\n{e}", parent=parent)
        return False
    msg = f"Added {added} student(s)."
    if skipped:
        msg += f"\nSkipped {skipped} row(s):\n\n" + "\n".join(problems[:15])
        if len(problems) > 15:
            msg += f"\n... and {len(problems) - 15} more"
    (messagebox.showwarning if skipped else messagebox.showinfo)("Add via CSV", msg, parent=parent)
    return added > 0


def csv_remove(parent):
    """Ask for a CSV of admission numbers, show who will be removed, confirm, then delete."""
    path = filedialog.askopenfilename(parent=parent, title="CSV of admission numbers to REMOVE",
                                      filetypes=[("CSV", "*.csv")])
    if not path:
        return False
    try:
        found, not_found = db.find_students_for_removal(path)
    except Exception as e:
        messagebox.showerror("Remove via CSV", f"Could not read the file:\n{e}", parent=parent)
        return False
    if not found:
        messagebox.showinfo("Remove via CSV", "None of the admission numbers in the file were found.", parent=parent)
        return False
    names = "\n".join(f"  {s['adm_no']}  {s['name']}  ({s['class']}-{s['section']})" for s in found[:15])
    if len(found) > 15:
        names += f"\n  ... and {len(found) - 15} more"
    extra = f"\n\nNot found (ignored): {', '.join(not_found[:10])}" if not_found else ""
    if not messagebox.askyesno(
            "Remove via CSV",
            f"Permanently remove {len(found)} student(s)? Their attendance and marks will also be deleted."
            f"\n\n{names}{extra}", icon="warning", parent=parent):
        return False
    n = db.delete_students([s["student_id"] for s in found])
    messagebox.showinfo("Remove via CSV", f"Removed {n} student(s).", parent=parent)
    return True


def save_template(parent, kind):
    name = "add_students_template.csv" if kind == "add" else "remove_students_template.csv"
    path = filedialog.asksaveasfilename(parent=parent, defaultextension=".csv", initialfile=name,
                                        filetypes=[("CSV", "*.csv")])
    if path:
        (db.write_add_template if kind == "add" else db.write_remove_template)(path)
        messagebox.showinfo("Template", f"Template saved to\n{path}\n\nOpen it in Excel, fill it in, save as CSV.",
                            parent=parent)


def id_from_choice(choice):
    adm = choice.split(" - ")[0].strip()
    for s in db.search_students(adm):
        if s["adm_no"] == adm:
            return s["student_id"]
    return None


# =============================================================== login
class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title(f"{APP} - Login")
        self.geometry("420x560")
        self.resizable(False, False)
        self.configure(bg=SIDEBAR)
        setup_style(self)
        set_window_icon(self)

        self.logo = logo_image(170)
        if self.logo:
            tk.Label(self, image=self.logo, bg="white", padx=12, pady=8).pack(pady=(30, 12))
        else:
            tk.Label(self, text="CN", font=("Segoe UI Black", 34), fg="white", bg=ACCENT,
                     width=3).pack(pady=(40, 10))
        tk.Label(self, text=SCHOOL, font=("Segoe UI Semibold", 13), fg="white", bg=SIDEBAR).pack()
        tk.Label(self, text=APP, font=("Segoe UI", 10), fg="#94a3b8", bg=SIDEBAR).pack(pady=(0, 25))

        box = tk.Frame(self, bg=CARD, padx=30, pady=25)
        box.pack(padx=40, fill="x")
        ttk.Label(box, text="Username", style="Card.TLabel").pack(anchor="w")
        self.user = ttk.Entry(box, font=("Segoe UI", 11))
        self.user.pack(fill="x", pady=(2, 10))
        ttk.Label(box, text="Password", style="Card.TLabel").pack(anchor="w")
        self.pw = ttk.Entry(box, show="•", font=("Segoe UI", 11))
        self.pw.pack(fill="x", pady=(2, 15))
        ttk.Button(box, text="Login", style="Accent.TButton", command=self.login).pack(fill="x")
        tk.Label(self, text="Default login: admin / admin123", fg="#94a3b8", bg=SIDEBAR,
                 font=("Segoe UI", 9)).pack(pady=12)

        self.user.insert(0, "admin")
        self.pw.focus()
        self.bind("<Return>", lambda e: self.login())

    def login(self):
        role = db.check_login(self.user.get().strip(), self.pw.get())
        if not role:
            messagebox.showerror("Login failed", "Wrong username or password.")
            return
        username = self.user.get().strip()
        self.destroy()
        MainApp(username, role).mainloop()


# =============================================================== main window
class MainApp(tk.Tk):
    def __init__(self, username, role):
        super().__init__()
        self.username, self.role = username, role
        self.title(f"{APP} - {SCHOOL}")
        self.geometry("1280x760")
        self.minsize(1100, 680)
        self.configure(bg=BG)
        setup_style(self)

        set_window_icon(self)
        side = tk.Frame(self, bg=SIDEBAR, width=220)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        self.logo = logo_image(150)
        if self.logo:
            tk.Label(side, image=self.logo, bg="white", padx=10, pady=6).pack(pady=(20, 10))
        tk.Label(side, text="Sheth C.N. English" + chr(10) + "Medium School", font=("Segoe UI Black", 13), fg="white",
                 bg=SIDEBAR, justify="left").pack(pady=(0 if self.logo else 25, 0), padx=20, anchor="w")
        tk.Label(side, text="Student Management", font=("Segoe UI", 9), fg="#94a3b8",
                 bg=SIDEBAR).pack(padx=20, anchor="w", pady=(0, 25))

        self.content = tk.Frame(self, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)

        self.pages = {
            "Dashboard": DashboardPage, "Students": StudentsPage, "Attendance": AttendancePage,
            "Marks": MarksPage, "Reports & Charts": ReportsPage, "Data & Settings": DataPage,
        }
        self.buttons = {}
        for name in self.pages:
            b = tk.Label(side, text="   " + name, font=("Segoe UI", 11), fg="#cbd5e1", bg=SIDEBAR,
                         anchor="w", padx=12, pady=10, cursor="hand2")
            b.pack(fill="x")
            b.bind("<Button-1>", lambda e, n=name: self.show(n))
            b.bind("<Enter>", lambda e, w=b: w.configure(bg=SIDEBAR_HOVER) if w.cget("fg") != "white" else None)
            b.bind("<Leave>", lambda e, w=b: w.configure(bg=SIDEBAR) if w.cget("fg") != "white" else None)
            self.buttons[name] = b

        tk.Label(side, text=f"Logged in as {username}", fg="#94a3b8", bg=SIDEBAR,
                 font=("Segoe UI", 9)).pack(side="bottom", pady=(0, 15))
        out = tk.Label(side, text="   Logout", font=("Segoe UI", 11), fg="#fca5a5", bg=SIDEBAR,
                       anchor="w", padx=12, pady=10, cursor="hand2")
        out.pack(side="bottom", fill="x")
        out.bind("<Button-1>", lambda e: self.logout())

        self.current = None
        self.show("Dashboard")

    def show(self, name):
        if self.current:
            self.current.destroy()
        for n, b in self.buttons.items():
            b.configure(bg=ACCENT if n == name else SIDEBAR, fg="white" if n == name else "#cbd5e1")
        self.current = self.pages[name](self.content, self)
        self.current.pack(fill="both", expand=True, padx=25, pady=20)

    def logout(self):
        if messagebox.askyesno("Logout", "Do you want to logout?"):
            self.destroy()
            LoginWindow().mainloop()


class Page(tk.Frame):
    def __init__(self, parent, app, title, subtitle=""):
        super().__init__(parent, bg=BG)
        self.app = app
        head = tk.Frame(self, bg=BG)
        head.pack(fill="x", pady=(0, 15))
        ttk.Label(head, text=title, style="H1.TLabel").pack(side="left")
        if subtitle:
            ttk.Label(head, text="   " + subtitle, foreground=MUTED).pack(side="left", pady=(8, 0))

    def card(self, parent=None, **pack):
        f = tk.Frame(parent or self, bg=CARD, padx=15, pady=12,
                     highlightbackground="#e2e8f0", highlightthickness=1)
        if pack:
            f.pack(**pack)
        return f


# =============================================================== dashboard
class DashboardPage(Page):
    def __init__(self, parent, app):
        super().__init__(parent, app, "Dashboard", date.today().strftime("%A, %d %B %Y"))
        st = db.stats()
        last, marked, present = db.today_attendance_summary()
        att = f"{100 * present / marked:.0f}%" if marked else "-"

        row = tk.Frame(self, bg=BG)
        row.pack(fill="x")
        tiles = [("Total Students", st["students"], ACCENT),
                 ("Boys / Girls", f"{st['boys']} / {st['girls']}", "#7c3aed"),
                 ("Class Divisions", st["classes"], AMBER),
                 (f"Attendance ({last or '-'})", att, GREEN),
                 ("Average Marks", f"{st['avg_pct']}%", "#0891b2")]
        for i, (label, value, colour) in enumerate(tiles):
            c = tk.Frame(row, bg=CARD, highlightbackground="#e2e8f0", highlightthickness=1)
            c.grid(row=0, column=i, sticky="nsew", padx=(0 if i == 0 else 12, 0))
            row.columnconfigure(i, weight=1)
            tk.Frame(c, bg=colour, height=4).pack(fill="x")
            tk.Label(c, text=label, bg=CARD, fg=MUTED, font=("Segoe UI", 10)).pack(anchor="w", padx=15, pady=(10, 0))
            tk.Label(c, text=value, bg=CARD, fg=TEXT, font=("Segoe UI Semibold", 22)).pack(anchor="w", padx=15, pady=(0, 12))

        charts = tk.Frame(self, bg=BG)
        charts.pack(fill="both", expand=True, pady=(15, 0))
        charts.columnconfigure(0, weight=3)
        charts.columnconfigure(1, weight=2)
        charts.rowconfigure(0, weight=1)

        left = self.card(charts)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        fig = Figure(figsize=(6, 3.6), dpi=100)
        ax = fig.add_subplot(111)
        data = db.class_strength()
        bars = ax.bar([c for c, _ in data], [n for _, n in data], color=ACCENT, width=0.55)
        ax.bar_label(bars, padding=2)
        ax.set_title("Class-wise Strength", loc="left", fontsize=11)
        ax.set_xlabel("Class")
        ax.set_ylabel("Students")
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        FigureCanvasTkAgg(fig, left).get_tk_widget().pack(fill="both", expand=True)

        right = self.card(charts)
        right.grid(row=0, column=1, sticky="nsew")
        ttk.Label(right, text="Top 5 - Half Yearly", style="H2.TLabel").pack(anchor="w", pady=(0, 8))
        fr, tree = make_tree(right, ("Rank", "Name", "Class", "%"), (45, 150, 105, 55), height=6)
        fr.pack(fill="both", expand=True)
        fill_tree(tree, [(t["student_id"], (i + 1, t["name"], f"{t['class']}-{t['section']}", t["pct"]))
                         for i, t in enumerate(db.toppers("Half Yearly", limit=5))])
        ttk.Label(right, text="Quick actions", style="H2.TLabel").pack(anchor="w", pady=(14, 6))
        for text, page in (("+ Add Student", "Students"), ("Mark Attendance", "Attendance"),
                           ("Enter Marks", "Marks")):
            ttk.Button(right, text=text, command=lambda p=page: app.show(p)).pack(fill="x", pady=2)


# =============================================================== students
class StudentsPage(Page):
    FIELDS = [("adm_no", "Admission No"), ("name", "Full Name *"), ("gender", "Gender *"),
              ("dob", "Date of Birth (YYYY-MM-DD)"), ("class", "Class *"), ("section", "Division *"),
              ("roll_no", "Roll No"), ("guardian", "Guardian Name"),
              ("phone", "Phone (10 digits)"), ("address", "Address"),
              ("admission_date", "Admission Date (YYYY-MM-DD)")]

    def __init__(self, parent, app):
        super().__init__(parent, app, "Students", "Add, edit, search and delete student records")
        self.selected_id = None

        bar = self.card(fill="x", pady=(0, 12))
        ttk.Label(bar, text="Search", style="Card.TLabel").pack(side="left")
        self.q = ttk.Entry(bar, width=28)
        self.q.pack(side="left", padx=(6, 15))
        self.q.bind("<KeyRelease>", lambda e: self.refresh())
        ttk.Label(bar, text="Class", style="Card.TLabel").pack(side="left")
        self.f_cls = ttk.Combobox(bar, values=[""] + db.CLASSES, width=5, state="readonly")
        self.f_cls.pack(side="left", padx=(6, 15))
        ttk.Label(bar, text="Division", style="Card.TLabel").pack(side="left")
        self.f_sec = ttk.Combobox(bar, values=[""] + db.SECTIONS, width=11, state="readonly")
        self.f_sec.pack(side="left", padx=6)
        self.f_cls.bind("<<ComboboxSelected>>", lambda e: self.filter_class_changed())
        self.f_sec.bind("<<ComboboxSelected>>", lambda e: self.refresh())
        ttk.Button(bar, text="Clear", command=self.clear_filters).pack(side="left", padx=10)
        ttk.Button(bar, text="Remove via CSV", style="Danger.TButton",
                   command=lambda: csv_remove(self) and self.after_csv()).pack(side="right")
        ttk.Button(bar, text="Add via CSV", style="Accent.TButton",
                   command=lambda: csv_add(self) and self.after_csv()).pack(side="right", padx=6)
        self.count = ttk.Label(bar, style="Muted.TLabel")
        self.count.pack(side="right", padx=10)

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)
        listcard = self.card(body)          # packed after the form so the form always keeps its width
        cols = ("Adm No", "Name", "Class", "Roll", "Gender", "Phone")
        fr, self.tree = make_tree(listcard, cols, (75, 170, 115, 45, 65, 100))
        fr.pack(fill="both", expand=True)
        self.tree.bind("<<TreeviewSelect>>", self.on_select)

        form = self.card(body, side="right", fill="y", padx=(12, 0))
        listcard.pack(side="left", fill="both", expand=True)
        ttk.Label(form, text="Student Details", style="H2.TLabel").grid(row=0, column=0, columnspan=2, sticky="w", pady=(0, 8))
        self.vars = {}
        self.widgets = {}
        for i, (key, label) in enumerate(self.FIELDS):
            r, c = 1 + (i // 2) * 2, i % 2
            ttk.Label(form, text=label, style="Muted.TLabel").grid(row=r, column=c, sticky="w", padx=4)
            v = tk.StringVar()
            if key in ("gender", "class", "section"):
                values = {"gender": ["Male", "Female", "Other"], "class": db.CLASSES, "section": []}[key]
                w = ttk.Combobox(form, textvariable=v, values=values, state="readonly", width=19)
            else:
                w = ttk.Entry(form, textvariable=v, width=21)
            if key == "adm_no":
                w.configure(state="readonly")
            w.grid(row=r + 1, column=c, sticky="we", padx=4, pady=(0, 8))
            self.vars[key] = v
            self.widgets[key] = w
        self.widgets["class"].bind("<<ComboboxSelected>>", lambda e: self.form_class_changed())
        self.widgets["section"].bind("<<ComboboxSelected>>", lambda e: self.update_stream_note())
        self.stream_note = ttk.Label(form, style="Muted.TLabel")
        self.stream_note.grid(row=19, column=0, columnspan=2, sticky="w", padx=4)

        btns = tk.Frame(form, bg=CARD)
        btns.grid(row=20, column=0, columnspan=2, sticky="we", pady=(8, 0))
        ttk.Button(btns, text="New", command=self.new).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btns, text="Save", style="Accent.TButton", command=self.save).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(btns, text="Delete", style="Danger.TButton", command=self.delete).pack(side="left", expand=True, fill="x", padx=2)
        ttk.Button(form, text="View Report Card", command=self.open_card).grid(
            row=21, column=0, columnspan=2, sticky="we", padx=2, pady=(8, 0))

        self.new()
        self.refresh()

    def clear_filters(self):
        self.q.delete(0, "end")
        self.f_cls.set("")
        self.f_sec.configure(values=[""] + db.SECTIONS)
        self.f_sec.set("")
        self.refresh()

    def filter_class_changed(self):
        cls = self.f_cls.get()
        divs = db.sections_for(cls) if cls else db.SECTIONS
        self.f_sec.configure(values=[""] + divs)
        if self.f_sec.get() not in divs:
            self.f_sec.set("")
        self.refresh()

    def form_class_changed(self):
        divs = db.sections_for(self.vars["class"].get())
        self.widgets["section"].configure(values=divs)
        if self.vars["section"].get() not in divs:
            self.vars["section"].set("")
        self.update_stream_note()

    def update_stream_note(self):
        cls, sec = self.vars["class"].get(), self.vars["section"].get()
        if cls and sec:
            subs = db.subjects_for(db.stream_of(cls, sec))
            self.stream_note.configure(text="Subjects: " + ", ".join(subs), wraplength=330)
        else:
            self.stream_note.configure(text="")

    def after_csv(self):
        self.new()
        self.refresh()

    def refresh(self):
        rows = db.search_students(self.q.get().strip(), self.f_cls.get(), self.f_sec.get())
        fill_tree(self.tree, [(s["student_id"], (s["adm_no"], s["name"], f"{s['class']}-{s['section']}",
                                                 s["roll_no"] or "", s["gender"], s["phone"] or ""))
                              for s in rows])
        self.count.configure(text=f"{len(rows)} student(s)")

    def on_select(self, _):
        sel = self.tree.selection()
        if not sel:
            return
        s = db.get_student(int(sel[0]))
        self.selected_id = s["student_id"]
        for k, v in self.vars.items():
            v.set("" if s[k] is None else str(s[k]))
        self.widgets["section"].configure(values=db.sections_for(s["class"]))
        self.update_stream_note()

    def new(self):
        self.selected_id = None
        self.tree.selection_remove(self.tree.selection())
        for v in self.vars.values():
            v.set("")
        self.widgets["section"].configure(values=[])
        self.vars["adm_no"].set(db.next_adm_no())
        self.vars["admission_date"].set(date.today().isoformat())
        self.update_stream_note()

    def save(self):
        d = {k: v.get().strip() or None for k, v in self.vars.items()}
        errors = []
        for k in ("name", "gender", "class", "section"):
            if not d[k]:
                errors.append(f"{dict(self.FIELDS)[k].rstrip(' *')} is required.")
        if d["class"] and d["section"]:
            err = db.check_class_section(d["class"], d["section"])
            if err:
                errors.append(err)
        for k in ("dob", "admission_date"):
            if d[k] and not valid_date(d[k]):
                errors.append(f"{dict(self.FIELDS)[k]} must be a valid date like 2008-05-21.")
        if d["phone"] and not re.fullmatch(r"\d{10}", d["phone"]):
            errors.append("Phone must be exactly 10 digits.")
        if d["roll_no"]:
            if not d["roll_no"].isdigit():
                errors.append("Roll No must be a number.")
            else:
                d["roll_no"] = int(d["roll_no"])
        if errors:
            messagebox.showerror("Check the form", "\n".join(errors))
            return
        if self.selected_id:
            db.update_student(self.selected_id, d)
            messagebox.showinfo("Saved", f"{d['name']}'s record was updated.")
        else:
            self.selected_id = db.add_student(d)
            messagebox.showinfo("Saved", f"{d['name']} was added with admission no {d['adm_no']}.")
        self.refresh()
        if self.tree.exists(str(self.selected_id)):
            self.tree.selection_set(str(self.selected_id))
            self.tree.see(str(self.selected_id))

    def delete(self):
        if not self.selected_id:
            messagebox.showwarning("Delete", "Select a student first.")
            return
        name = self.vars["name"].get()
        if messagebox.askyesno("Delete", f"Delete {name}? Their attendance and marks will also be deleted."):
            db.delete_student(self.selected_id)
            self.new()
            self.refresh()

    def open_card(self):
        if not self.selected_id:
            messagebox.showwarning("Report card", "Select a student first.")
            return
        ReportCardWindow(self, self.selected_id)


# =============================================================== attendance
class ClassPicker(tk.Frame):
    """Class + section selectors used by attendance, marks and reports."""

    def __init__(self, parent, on_change=None):
        super().__init__(parent, bg=CARD)
        self.on_change = on_change
        ttk.Label(self, text="Class", style="Card.TLabel").pack(side="left")
        self.cls = ttk.Combobox(self, values=db.CLASSES, width=5, state="readonly")
        self.cls.pack(side="left", padx=(6, 12))
        ttk.Label(self, text="Division", style="Card.TLabel").pack(side="left")
        self.sec = ttk.Combobox(self, width=11, state="readonly")
        self.sec.pack(side="left", padx=(6, 12))
        self.cls.set("XII")
        self.class_changed(notify=False)
        self.sec.set("Commerce")
        self.cls.bind("<<ComboboxSelected>>", lambda e: self.class_changed())
        self.sec.bind("<<ComboboxSelected>>", lambda e: on_change and on_change())

    def class_changed(self, notify=True):
        divs = db.sections_for(self.cls.get())
        self.sec.configure(values=divs)
        if self.sec.get() not in divs:
            self.sec.set(divs[0])
        if notify and self.on_change:
            self.on_change()

    def get(self):
        return self.cls.get(), self.sec.get()

    def stream(self):
        return db.stream_of(*self.get())


class AttendancePage(Page):
    LABEL = {"P": "Present", "A": "Absent", "L": "Leave", "": "Not marked"}

    def __init__(self, parent, app):
        super().__init__(parent, app, "Attendance", "Select a class and date, mark, then Save")
        bar = self.card(fill="x", pady=(0, 12))
        self.picker = ClassPicker(bar, self.load)
        self.picker.pack(side="left")
        ttk.Label(bar, text="Date", style="Card.TLabel").pack(side="left")
        self.day = ttk.Entry(bar, width=12)
        self.day.insert(0, date.today().isoformat())
        self.day.pack(side="left", padx=6)
        ttk.Button(bar, text="Load", command=self.load).pack(side="left", padx=6)
        ttk.Button(bar, text="Save Attendance", style="Accent.TButton", command=self.save).pack(side="right")

        body = tk.Frame(self, bg=BG)
        body.pack(fill="both", expand=True)
        listcard = self.card(body, side="left", fill="both", expand=True)
        fr, self.tree = make_tree(listcard, ("Roll", "Name", "Status", "Overall %"), (60, 260, 120, 90))
        fr.pack(fill="both", expand=True)
        for tag, colour in (("P", GREEN), ("A", RED), ("L", AMBER), ("", MUTED)):
            self.tree.tag_configure("s" + tag, foreground=colour)
        self.tree.bind("<Double-1>", lambda e: self.cycle())
        ttk.Label(listcard, text="Tip: double-click a row to switch Present → Absent → Leave. "
                                 "Ctrl/Shift-click to select many.", style="Muted.TLabel").pack(anchor="w", pady=(8, 0))

        side = self.card(body, side="left", fill="y", padx=(12, 0))
        ttk.Label(side, text="Mark selected as", style="H2.TLabel").pack(anchor="w", pady=(0, 8))
        for st in ("P", "A", "L"):
            ttk.Button(side, text=self.LABEL[st], command=lambda s=st: self.mark(s)).pack(fill="x", pady=2)
        ttk.Separator(side).pack(fill="x", pady=10)
        ttk.Button(side, text="Mark ALL Present", command=self.all_present).pack(fill="x")
        self.summary = tk.Label(side, bg=CARD, fg=TEXT, font=("Segoe UI", 11), justify="left")
        self.summary.pack(anchor="w", pady=(20, 0))
        self.status = {}
        self.load()

    def load(self):
        d = self.day.get().strip()
        if not valid_date(d):
            messagebox.showerror("Date", "Enter the date as YYYY-MM-DD.")
            return
        cls, sec = self.picker.get()
        rows = db.get_attendance(cls, sec, d)
        overall = {r["student_id"]: r["pct"] for r in db.attendance_percent(cls=cls, section=sec)}
        self.tree.delete(*self.tree.get_children())
        self.status = {}
        for r in rows:
            self.status[r["student_id"]] = r["status"]
            self.tree.insert("", "end", iid=str(r["student_id"]),
                             values=(r["roll_no"], r["name"], self.LABEL[r["status"]],
                                     f"{overall.get(r['student_id'], '-')}"),
                             tags=("s" + r["status"],))
        self.update_summary()

    def set_status(self, sid, st):
        self.status[sid] = st
        vals = list(self.tree.item(str(sid), "values"))
        vals[2] = self.LABEL[st]
        self.tree.item(str(sid), values=vals, tags=("s" + st,))

    def mark(self, st):
        for iid in self.tree.selection():
            self.set_status(int(iid), st)
        self.update_summary()

    def cycle(self):
        nxt = {"P": "A", "A": "L", "L": "P", "": "P"}
        for iid in self.tree.selection():
            self.set_status(int(iid), nxt[self.status[int(iid)]])
        self.update_summary()

    def all_present(self):
        for sid in self.status:
            self.set_status(sid, "P")
        self.update_summary()

    def update_summary(self):
        vals = list(self.status.values())
        self.summary.configure(text=f"Students:  {len(vals)}\nPresent:  {vals.count('P')}\n"
                                    f"Absent:  {vals.count('A')}\nLeave:  {vals.count('L')}\n"
                                    f"Not marked:  {vals.count('')}")

    def save(self):
        if not self.status:
            return
        if "" in self.status.values():
            if not messagebox.askyesno("Unmarked", "Some students are not marked. Mark them Present and save?"):
                return
        db.save_attendance(self.day.get().strip(), {k: v or "P" for k, v in self.status.items()})
        messagebox.showinfo("Saved", "Attendance saved.")
        self.load()


# =============================================================== marks
class MarksPage(Page):
    def __init__(self, parent, app):
        super().__init__(parent, app, "Marks Entry", "Load a sheet, double-click a mark to edit, then Save")
        bar = self.card(fill="x", pady=(0, 12))
        self.picker = ClassPicker(bar, self.update_subjects)
        self.picker.pack(side="left")
        ttk.Label(bar, text="Exam", style="Card.TLabel").pack(side="left")
        self.exam = ttk.Combobox(bar, values=db.EXAMS, width=12, state="readonly")
        self.exam.set("Half Yearly")
        self.exam.pack(side="left", padx=(6, 12))
        ttk.Label(bar, text="Subject", style="Card.TLabel").pack(side="left")
        self.subject = ttk.Combobox(bar, width=20, state="readonly")
        self.subject.pack(side="left", padx=(6, 12))
        ttk.Label(bar, text="Out of", style="Card.TLabel").pack(side="left")
        self.maxm = ttk.Entry(bar, width=5)
        self.maxm.pack(side="left", padx=6)
        ttk.Button(bar, text="Load", command=self.load).pack(side="left", padx=6)
        ttk.Button(bar, text="Save Marks", style="Accent.TButton", command=self.save).pack(side="right")
        for cb in (self.exam, self.subject):
            cb.bind("<<ComboboxSelected>>", lambda e: self.load())

        card = self.card(fill="both", expand=True)
        fr, self.tree = make_tree(card, ("Roll", "Name", "Marks", "Percent", "Grade"), (60, 280, 90, 90, 80))
        fr.pack(fill="both", expand=True)
        self.tree.bind("<Double-1>", self.edit_cell)
        self.info = ttk.Label(card, style="Muted.TLabel")
        self.info.pack(anchor="w", pady=(8, 0))
        self.marks = {}
        self.editor = None
        self.update_subjects()

    def update_subjects(self):
        subs = db.subjects_for(self.picker.stream())
        self.subject.configure(values=subs)
        if self.subject.get() not in subs:
            self.subject.set(subs[0])
        self.load()

    def max_marks(self):
        try:
            m = float(self.maxm.get())
            return m if m > 0 else None
        except ValueError:
            return None

    def load(self):
        cls, sec = self.picker.get()
        rows = db.get_marks_sheet(cls, sec, self.exam.get(), self.subject.get())
        default_max = 25 if self.exam.get().startswith("Unit") else 80
        mx = next((r["max_marks"] for r in rows if r["marks"] is not None), default_max)
        self.maxm.delete(0, "end")
        self.maxm.insert(0, f"{mx:g}")
        self.marks = {r["student_id"]: r["marks"] for r in rows}
        self.tree.delete(*self.tree.get_children())
        for r in rows:
            self.tree.insert("", "end", iid=str(r["student_id"]), values=(r["roll_no"], r["name"], "", "", ""))
            self.redraw(r["student_id"])
        self.update_info()

    def redraw(self, sid):
        m, mx = self.marks[sid], self.max_marks() or 100
        vals = list(self.tree.item(str(sid), "values"))
        if m is None:
            vals[2:] = ["-", "", ""]
        else:
            pct = 100 * m / mx
            vals[2:] = [f"{m:g}", f"{pct:.1f}%", db.grade(pct)]
        self.tree.item(str(sid), values=vals)

    def update_info(self):
        got = [m for m in self.marks.values() if m is not None]
        mx = self.max_marks() or 100
        if got:
            self.info.configure(text=f"Entered: {len(got)}/{len(self.marks)}    Class average: "
                                     f"{sum(got) / len(got):.1f}/{mx:g}    Highest: {max(got):g}    "
                                     f"Lowest: {min(got):g}    Failed (<33%): {sum(100 * m / mx < 33 for m in got)}")
        else:
            self.info.configure(text=f"No marks entered yet ({len(self.marks)} students).")

    def edit_cell(self, event):
        iid = self.tree.identify_row(event.y)
        if not iid:
            return
        x, y, w, h = self.tree.bbox(iid, "#3")
        sid = int(iid)
        if self.editor:
            self.editor.destroy()
        e = self.editor = ttk.Entry(self.tree, justify="center")
        e.place(x=x, y=y, width=w, height=h)
        if self.marks[sid] is not None:
            e.insert(0, f"{self.marks[sid]:g}")
        e.select_range(0, "end")
        e.focus()

        def commit(move=0, silent=False):
            if self.editor is not e:
                return
            text = e.get().strip()
            mx = self.max_marks()
            if text == "":
                self.marks[sid] = None
            else:
                try:
                    val = float(text)
                    if mx is None or not 0 <= val <= mx:
                        raise ValueError
                except ValueError:
                    self.editor = None
                    e.destroy()
                    if not silent:
                        messagebox.showerror("Marks", f"Marks must be a number from 0 to {mx or '?'}"
                                                      " (check the 'Out of' box).")
                    return
                self.marks[sid] = val
            self.editor = None
            e.destroy()
            self.redraw(sid)
            self.update_info()
            if move:
                nxt = self.tree.next(iid)
                if nxt:
                    self.tree.selection_set(nxt)
                    self.tree.see(nxt)
                    self.tree.update_idletasks()
                    bx = self.tree.bbox(nxt, "#3")
                    if bx:
                        self.edit_cell(type("E", (), {"y": bx[1] + 2})())

        e.bind("<Return>", lambda ev: commit(1))
        e.bind("<Down>", lambda ev: commit(1))
        e.bind("<Escape>", lambda ev: (setattr(self, "editor", None), e.destroy()))
        e.bind("<FocusOut>", lambda ev: commit(0, silent=True))

    def save(self):
        mx = self.max_marks()
        if mx is None:
            messagebox.showerror("Out of", "Enter valid maximum marks.")
            return
        db.save_marks(self.exam.get(), self.subject.get(), self.marks, mx)
        messagebox.showinfo("Saved", f"{self.subject.get()} marks for {self.exam.get()} saved.")
        self.load()


# =============================================================== report card
class ReportCardWindow(tk.Toplevel):
    def __init__(self, parent, student_id):
        super().__init__(parent)
        s = db.get_student(student_id)
        self.title(f"Report Card - {s['name']}")
        self.geometry("860x720")
        self.configure(bg=CARD)
        self.logo = logo_image(110)
        if self.logo:
            tk.Label(self, image=self.logo, bg=CARD).pack(pady=(14, 0))

        tk.Label(self, text=SCHOOL.upper(), font=("Segoe UI Black", 15), bg=CARD, fg="#1a237e").pack(pady=(6 if self.logo else 18, 0))
        tk.Label(self, text="PROGRESS REPORT  2025-26", font=("Segoe UI Semibold", 11), bg=CARD).pack()
        info = tk.Frame(self, bg=CARD)
        info.pack(fill="x", padx=25, pady=12)
        att = db.attendance_percent(student_id)
        att_txt = f"{att[0]['present']}/{att[0]['days']} days ({att[0]['pct']}%)" if att else "-"
        details = [("Name", s["name"]), ("Admission No", s["adm_no"]),
                   ("Class", f"{s['class']} - {s['section']}"),
                   ("Roll No", s["roll_no"]), ("Guardian", s["guardian"] or "-"), ("Attendance", att_txt)]
        for i, (k, v) in enumerate(details):
            tk.Label(info, text=k + ":", bg=CARD, fg=MUTED).grid(row=i // 3, column=(i % 3) * 2, sticky="w", padx=(0, 4))
            tk.Label(info, text=v, bg=CARD, font=("Segoe UI Semibold", 10)).grid(row=i // 3, column=(i % 3) * 2 + 1, sticky="w", padx=(0, 25))

        card = db.report_card(student_id)
        if not card:
            tk.Label(self, text="No marks recorded yet.", bg=CARD, fg=MUTED).pack(pady=40)
            return
        exams = list(card)
        cols = ["Subject"] + exams
        fr, tree = make_tree(self, cols, [180] + [110] * len(exams), height=7)
        fr.pack(fill="x", padx=25)
        subjects = db.subjects_for(s["stream"])
        for subj in subjects + sorted({x[0] for e in exams for x in card[e]} - set(subjects)):
            row = [subj]
            for e in exams:
                hit = [x for x in card[e] if x[0] == subj]
                row.append(f"{hit[0][1]:g}/{hit[0][2]:g}" if hit else "-")
            if any(v != "-" for v in row[1:]):
                tree.insert("", "end", values=row)
        pcts = []
        totals = ["TOTAL"]
        grades = ["PERCENT / GRADE"]
        for e in exams:
            got = sum(x[1] for x in card[e])
            mx = sum(x[2] for x in card[e])
            pct = 100 * got / mx
            pcts.append(pct)
            totals.append(f"{got:g}/{mx:g}")
            grades.append(f"{pct:.1f}%  {db.grade(pct)}")
        tree.insert("", "end", values=totals, tags=("bold",))
        tree.insert("", "end", values=grades, tags=("bold",))
        tree.tag_configure("bold", font=("Segoe UI Semibold", 10), background="#eff6ff")

        fig = Figure(figsize=(7.5, 2.6), dpi=100)
        ax = fig.add_subplot(111)
        ax.plot(exams, pcts, marker="o", color=ACCENT, linewidth=2)
        for x, y in zip(exams, pcts):
            ax.annotate(f"{y:.1f}%", (x, y), textcoords="offset points", xytext=(0, 8), ha="center")
        ax.set_ylim(0, 105)
        ax.set_title("Progress across exams", loc="left", fontsize=10)
        ax.set_ylabel("Percent")
        ax.spines[["top", "right"]].set_visible(False)
        fig.tight_layout()
        FigureCanvasTkAgg(fig, self).get_tk_widget().pack(fill="both", expand=True, padx=25, pady=10)
        res = "PASS" if pcts[-1] >= 33 else "NEEDS IMPROVEMENT"
        tk.Label(self, text=f"Result ({exams[-1]}): {res}", bg=CARD, font=("Segoe UI Semibold", 11),
                 fg=GREEN if res == "PASS" else RED).pack(pady=(0, 12))


# =============================================================== reports
class ReportsPage(Page):
    REPORTS = ["Class-wise strength (bar)", "Gender ratio (pie)", "Subject-wise average (bar)",
               "Attendance % of a class (bar)", "Toppers of an exam (bar)", "Student progress (line)",
               "Marks distribution (histogram)"]

    def __init__(self, parent, app):
        super().__init__(parent, app, "Reports & Charts", "Matplotlib graphs from the SQL data")
        ctrl = self.card(side="left", fill="y")
        ttk.Label(ctrl, text="Report", style="H2.TLabel").pack(anchor="w")
        self.kind = ttk.Combobox(ctrl, values=self.REPORTS, state="readonly", width=30)
        self.kind.set(self.REPORTS[2])
        self.kind.pack(fill="x", pady=(4, 14))
        self.kind.bind("<<ComboboxSelected>>", lambda e: self.draw())

        ttk.Label(ctrl, text="Class / Division", style="Muted.TLabel").pack(anchor="w")
        self.picker = ClassPicker(ctrl, self.draw)
        self.picker.pack(anchor="w", pady=(2, 12))
        ttk.Label(ctrl, text="Exam", style="Muted.TLabel").pack(anchor="w")
        self.exam = ttk.Combobox(ctrl, values=db.EXAMS, state="readonly")
        self.exam.set("Half Yearly")
        self.exam.pack(fill="x", pady=(2, 12))
        self.exam.bind("<<ComboboxSelected>>", lambda e: self.draw())
        ttk.Label(ctrl, text="Student (for progress)", style="Muted.TLabel").pack(anchor="w")
        self.student = ttk.Combobox(ctrl, values=student_choices(), state="readonly")
        if self.student["values"]:
            self.student.current(0)
        self.student.pack(fill="x", pady=(2, 12))
        self.student.bind("<<ComboboxSelected>>", lambda e: self.draw())
        ttk.Button(ctrl, text="Show", style="Accent.TButton", command=self.draw).pack(fill="x", pady=(6, 4))
        ttk.Button(ctrl, text="Save chart as PNG", command=self.save_png).pack(fill="x", pady=4)
        ttk.Button(ctrl, text="Open report card", command=self.open_card).pack(fill="x", pady=4)

        self.chart = self.card(side="left", fill="both", expand=True, padx=(12, 0))
        self.fig = Figure(figsize=(8, 5.5), dpi=100)
        self.canvas = FigureCanvasTkAgg(self.fig, self.chart)
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.note = ttk.Label(self.chart, style="Muted.TLabel")
        self.note.pack(anchor="w")
        self.draw()

    def draw(self):
        self.fig.clear()
        ax = self.fig.add_subplot(111)
        ax.spines[["top", "right"]].set_visible(False)
        cls, sec = self.picker.get()
        exam = self.exam.get()
        k = self.REPORTS.index(self.kind.get())
        note = ""

        if k == 0:
            data = db.class_strength()
            b = ax.bar([c for c, _ in data], [n for _, n in data], color=CHART[0])
            ax.bar_label(b)
            ax.set(title="Number of students in each class", xlabel="Class", ylabel="Students")
        elif k == 1:
            st = db.stats()
            ax.pie([st["boys"], st["girls"]], labels=["Boys", "Girls"], autopct="%1.1f%%",
                   colors=[CHART[0], CHART[6]], startangle=90, wedgeprops={"width": 0.45})
            ax.set_title("Gender ratio of the school")
        elif k == 2:
            data = db.subject_averages(cls, sec, exam)
            if data:
                b = ax.bar([d["subject"] for d in data], [d["avg_pct"] for d in data], color=CHART[:len(data)])
                ax.bar_label(b, fmt="%.1f%%")
                ax.set_ylim(0, 105)
                ax.tick_params(axis="x", labelsize=8)
                ax.axhline(33, color=RED, linestyle="--", linewidth=1, label="Pass mark (33%)")
                ax.legend()
                weakest = min(data, key=lambda d: d["avg_pct"])
                note = f"Weakest subject: {weakest['subject']} ({weakest['avg_pct']}%)"
            ax.set(title=f"Subject-wise average - {cls}-{sec}, {exam}", ylabel="Average %")
        elif k == 3:
            data = db.attendance_percent(cls=cls, section=sec)
            if data:
                colours = [GREEN if d["pct"] >= 75 else RED for d in data]
                ax.bar([str(d["roll_no"]) for d in data], [d["pct"] for d in data], color=colours)
                ax.axhline(75, color=AMBER, linestyle="--", label="75% minimum")
                ax.set_ylim(0, 105)
                ax.legend()
                low = [d["name"] for d in data if d["pct"] < 75]
                note = f"Below 75%: {', '.join(low) if low else 'none'}"
            ax.set(title=f"Attendance % - {cls}-{sec}", xlabel="Roll No", ylabel="Attendance %")
        elif k == 4:
            data = db.toppers(exam, cls, sec, limit=10)[::-1]
            if data:
                b = ax.barh([d["name"] for d in data], [d["pct"] for d in data], color=CHART[0])
                ax.bar_label(b, fmt="%.1f%%", padding=3)
                ax.set_xlim(0, 110)
            ax.set(title=f"Top 10 - {cls} {sec}, {exam}", xlabel="Percent")
        elif k == 5:
            sid = id_from_choice(self.student.get()) if self.student.get() else None
            card = db.report_card(sid) if sid else {}
            if card:
                exams = list(card)
                pct = [100 * sum(x[1] for x in card[e]) / sum(x[2] for x in card[e]) for e in exams]
                ax.plot(exams, pct, marker="o", linewidth=2.5, color=CHART[0], label="Overall")
                for i, subj in enumerate(sorted({x[0] for e in exams for x in card[e]})):
                    ys = [next((100 * x[1] / x[2] for x in card[e] if x[0] == subj), None) for e in exams]
                    ax.plot(exams, ys, marker=".", linewidth=1, alpha=0.6, color=CHART[(i + 1) % len(CHART)], label=subj)
                ax.set_ylim(0, 105)
                ax.legend(fontsize=8, loc="lower right")
            ax.set(title=f"Progress - {self.student.get()}", ylabel="Percent")
        elif k == 6:
            with db.connect() as con:
                vals = [r[0] for r in con.execute(
                    """SELECT 100.0 * m.marks / m.max_marks FROM marks m JOIN students s ON s.student_id = m.student_id
                       WHERE s.class = ? AND s.section = ? AND m.exam = ?""", (cls, sec, exam))]
            if vals:
                ax.hist(vals, bins=range(0, 101, 10), color=CHART[0], edgecolor="white")
                note = f"{len(vals)} subject marks plotted"
            ax.set(title=f"Marks distribution - {cls}-{sec}, {exam}", xlabel="Percent", ylabel="Count")

        if not ax.has_data() and k != 1:
            ax.text(0.5, 0.5, "No data for this selection", ha="center", va="center",
                    transform=ax.transAxes, color=MUTED, fontsize=12)
        self.fig.tight_layout()
        self.canvas.draw()
        self.note.configure(text=note)

    def save_png(self):
        path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG image", "*.png")],
                                            initialfile="chart.png")
        if path:
            self.fig.savefig(path, dpi=150)
            messagebox.showinfo("Saved", f"Chart saved to\n{path}")

    def open_card(self):
        sid = id_from_choice(self.student.get()) if self.student.get() else None
        if sid:
            ReportCardWindow(self, sid)


# =============================================================== data & settings
class DataPage(Page):
    def __init__(self, parent, app):
        super().__init__(parent, app, "Data & Settings", "CSV import/export with pandas, backup, password")
        grid = tk.Frame(self, bg=BG)
        grid.pack(fill="x")
        for i in range(2):
            grid.columnconfigure(i, weight=1)

        def box(r, c, title, text):
            f = self.card(grid)
            f.grid(row=r, column=c, sticky="nsew", padx=(0, 12) if c == 0 else 0, pady=(0, 12))
            ttk.Label(f, text=title, style="H2.TLabel").pack(anchor="w")
            ttk.Label(f, text=text, style="Muted.TLabel", wraplength=420).pack(anchor="w", pady=(2, 10))
            return f

        f = box(0, 0, "Export to CSV", "Save the students list, or a marks sheet (one row per student per "
                                       "exam, one column per subject), as CSV files you can open in Excel.")
        ttk.Button(f, text="Export students.csv", command=self.export_students).pack(side="left", padx=(0, 6))
        ttk.Button(f, text="Export marks.csv", command=self.export_marks).pack(side="left")

        f = box(0, 1, "Add new students from CSV",
                "Columns needed: name, gender, class (V-XII), section (A/B for V-X; Science/Commerce/"
                "Humanities for XI-XII). Optional: adm_no (blank = automatic), dob, roll_no, guardian, "
                "phone, address, admission_date. Invalid rows are skipped and listed.")
        ttk.Button(f, text="Add via CSV...", style="Accent.TButton",
                   command=lambda: csv_add(self)).pack(side="left", padx=(0, 6))
        ttk.Button(f, text="Download template", command=lambda: save_template(self, "add")).pack(side="left")

        f = box(1, 1, "Remove students using CSV",
                "A CSV with one column 'adm_no' listing the admission numbers to remove (e.g. students who "
                "left). You will see the list and must confirm before anything is deleted.")
        ttk.Button(f, text="Remove via CSV...", style="Danger.TButton",
                   command=lambda: csv_remove(self)).pack(side="left", padx=(0, 6))
        ttk.Button(f, text="Download template", command=lambda: save_template(self, "remove")).pack(side="left")

        f = box(1, 0, "Backup database", "Copy the whole SQL database (school.db) to a safe place.")
        ttk.Button(f, text="Backup now", command=self.backup).pack(anchor="w")

        f = box(2, 0, "Change password", f"Logged in as '{app.username}'.")
        row = tk.Frame(f, bg=CARD)
        row.pack(anchor="w")
        self.pw1 = ttk.Entry(row, show="•", width=16)
        self.pw2 = ttk.Entry(row, show="•", width=16)
        ttk.Label(row, text="New", style="Card.TLabel").pack(side="left")
        self.pw1.pack(side="left", padx=(4, 10))
        ttk.Label(row, text="Confirm", style="Card.TLabel").pack(side="left")
        self.pw2.pack(side="left", padx=4)
        ttk.Button(row, text="Change", command=self.change_pw).pack(side="left", padx=6)

    def export_students(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="students.csv",
                                            filetypes=[("CSV", "*.csv")])
        if path:
            n = db.export_students_csv(path)
            messagebox.showinfo("Exported", f"{n} students saved to\n{path}")

    def export_marks(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv", initialfile="marks.csv",
                                            filetypes=[("CSV", "*.csv")])
        if path:
            n = db.export_marks_csv(path)
            messagebox.showinfo("Exported", f"{n} rows saved to\n{path}")

    def backup(self):
        path = filedialog.asksaveasfilename(defaultextension=".db",
                                            initialfile=f"school_backup_{date.today()}.db",
                                            filetypes=[("Database", "*.db")])
        if path:
            shutil.copy(db.DB_FILE, path)
            messagebox.showinfo("Backup", f"Backup saved to\n{path}")

    def change_pw(self):
        a, b = self.pw1.get(), self.pw2.get()
        if len(a) < 6:
            messagebox.showerror("Password", "Use at least 6 characters.")
        elif a != b:
            messagebox.showerror("Password", "The two passwords do not match.")
        else:
            db.change_password(self.app.username, a)
            self.pw1.delete(0, "end")
            self.pw2.delete(0, "end")
            messagebox.showinfo("Password", "Password changed.")


if __name__ == "__main__":
    db.init_db()
    LoginWindow().mainloop()
