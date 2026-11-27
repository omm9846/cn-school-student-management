"""
BACK END of the Student Management System.

Every read and write to the SQL database goes through this module.
The front end (app.py) never writes SQL itself; it calls these functions.
"""
import hashlib
import os
import random
import sqlite3
from datetime import date, timedelta

import pandas as pd

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "school.db")
SCHEMA_FILE = os.path.join(BASE_DIR, "schema.sql")

CLASSES = ["V", "VI", "VII", "VIII", "IX", "X", "XI", "XII"]
SENIOR = ("XI", "XII")                               # classes divided by stream
JUNIOR_DIVISIONS = ["A", "B"]                         # std V to X
STREAMS = ["Science", "Commerce", "Humanities"]      # std XI and XII
SECTIONS = JUNIOR_DIVISIONS + STREAMS                # every division in the school
EXAMS = ["Unit Test 1", "Half Yearly", "Unit Test 2", "Pre Board", "Annual"]

SUBJECTS = {
    "Science": ["English", "Physics", "Chemistry", "Mathematics", "Computer Science"],
    "Commerce": ["English", "Accountancy", "Business Studies", "Economics", "Informatics Practices"],
    "Humanities": ["English", "History", "Political Science", "Geography", "Informatics Practices"],
    "-": ["English", "Hindi", "Mathematics", "Science", "Social Science"],
}


# ---------------------------------------------------------------- helpers
def connect():
    con = sqlite3.connect(DB_FILE)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    return con


def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()


def subjects_for(stream):
    return SUBJECTS.get(stream or "-", SUBJECTS["-"])


def sections_for(cls):
    """Divisions allowed in a class: A/B for V-X, streams for XI-XII."""
    return STREAMS if cls in SENIOR else JUNIOR_DIVISIONS


def stream_of(cls, section):
    return section if cls in SENIOR else "-"


def check_class_section(cls, section):
    """Returns an error message, or None if the class/division pair is valid."""
    if cls not in CLASSES:
        return f"Class must be one of {', '.join(CLASSES)}."
    if section not in sections_for(cls):
        return f"Division for class {cls} must be one of {', '.join(sections_for(cls))}."
    return None


def grade(pct):
    """CBSE 8-point grading scale."""
    for limit, g in ((91, "A1"), (81, "A2"), (71, "B1"), (61, "B2"),
                     (51, "C1"), (41, "C2"), (33, "D")):
        if pct >= limit:
            return g
    return "E"


# ---------------------------------------------------------------- setup
def init_db():
    new = not os.path.exists(DB_FILE)
    with connect() as con, open(SCHEMA_FILE, encoding="utf-8") as f:
        con.executescript(f.read())
        if con.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 0:
            con.execute("INSERT INTO users VALUES (?, ?, ?)",
                        ("admin", hash_password("admin123"), "admin"))
    if new:
        seed_sample_data()


def check_login(username, password):
    with connect() as con:
        row = con.execute("SELECT role FROM users WHERE username = ? AND password_hash = ?",
                          (username, hash_password(password))).fetchone()
    return row["role"] if row else None


def change_password(username, new_pw):
    with connect() as con:
        con.execute("UPDATE users SET password_hash = ? WHERE username = ?",
                    (hash_password(new_pw), username))


# ---------------------------------------------------------------- students
STUDENT_FIELDS = ["adm_no", "name", "gender", "dob", "class", "section", "stream",
                  "roll_no", "guardian", "phone", "address", "admission_date"]


def add_student(data, con=None):
    """Insert one student. Pass an open connection to insert many rows in one transaction."""
    data = {**data, "stream": stream_of(data.get("class"), data.get("section"))}
    cols = ", ".join(STUDENT_FIELDS)
    marks = ", ".join("?" for _ in STUDENT_FIELDS)
    sql = f"INSERT INTO students ({cols}) VALUES ({marks})"
    values = [data.get(f) for f in STUDENT_FIELDS]
    if con is not None:
        return con.execute(sql, values).lastrowid
    with connect() as con:
        return con.execute(sql, values).lastrowid


def update_student(student_id, data):
    data = {**data, "stream": stream_of(data.get("class"), data.get("section"))}
    sets = ", ".join(f"{f} = ?" for f in STUDENT_FIELDS)
    with connect() as con:
        con.execute(f"UPDATE students SET {sets} WHERE student_id = ?",
                    [data.get(f) for f in STUDENT_FIELDS] + [student_id])


def delete_student(student_id):
    with connect() as con:
        con.execute("DELETE FROM students WHERE student_id = ?", (student_id,))


def get_student(student_id):
    with connect() as con:
        row = con.execute("SELECT * FROM students WHERE student_id = ?", (student_id,)).fetchone()
    return dict(row) if row else None


def search_students(text="", cls="", section=""):
    sql = "SELECT * FROM students WHERE 1 = 1"
    args = []
    if text:
        sql += " AND (name LIKE ? OR adm_no LIKE ? OR phone LIKE ?)"
        args += [f"%{text}%"] * 3
    if cls:
        sql += " AND class = ?"
        args.append(cls)
    if section:
        sql += " AND section = ?"
        args.append(section)
    order = " ORDER BY CASE class " + " ".join(
        f"WHEN '{c}' THEN {i}" for i, c in enumerate(CLASSES)) + " END, section, roll_no"
    with connect() as con:
        return [dict(r) for r in con.execute(sql + order, args)]


def next_adm_no():
    with connect() as con:
        row = con.execute("SELECT MAX(CAST(SUBSTR(adm_no, 4) AS INTEGER)) FROM students").fetchone()
    return f"CNS{(row[0] or 1000) + 1}"


# ---------------------------------------------------------------- attendance
def get_attendance(cls, section, day):
    """Students of a class with their status on `day` (default 'P' if not marked)."""
    with connect() as con:
        rows = con.execute(
            """SELECT s.student_id, s.roll_no, s.name, COALESCE(a.status, '') AS status
               FROM students s
               LEFT JOIN attendance a ON a.student_id = s.student_id AND a.att_date = ?
               WHERE s.class = ? AND s.section = ? ORDER BY s.roll_no""",
            (day, cls, section)).fetchall()
    return [dict(r) for r in rows]


def save_attendance(day, statuses):
    """statuses: {student_id: 'P'|'A'|'L'}"""
    with connect() as con:
        con.executemany(
            """INSERT INTO attendance (student_id, att_date, status) VALUES (?, ?, ?)
               ON CONFLICT(student_id, att_date) DO UPDATE SET status = excluded.status""",
            [(sid, day, st) for sid, st in statuses.items()])


def attendance_percent(student_id=None, cls=None, section=None):
    sql = """SELECT s.student_id, s.name, s.roll_no,
                    COUNT(a.id) AS days,
                    SUM(a.status = 'P') AS present,
                    ROUND(100.0 * SUM(a.status = 'P') / COUNT(a.id), 1) AS pct
             FROM students s JOIN attendance a ON a.student_id = s.student_id WHERE 1 = 1"""
    args = []
    if student_id:
        sql += " AND s.student_id = ?"
        args.append(student_id)
    if cls:
        sql += " AND s.class = ?"
        args.append(cls)
    if section:
        sql += " AND s.section = ?"
        args.append(section)
    sql += " GROUP BY s.student_id ORDER BY s.roll_no"
    with connect() as con:
        return [dict(r) for r in con.execute(sql, args)]


def today_attendance_summary():
    with connect() as con:
        row = con.execute(
            """SELECT COUNT(*) AS marked, SUM(status = 'P') AS present
               FROM attendance WHERE att_date = (SELECT MAX(att_date) FROM attendance)""").fetchone()
        last = con.execute("SELECT MAX(att_date) FROM attendance").fetchone()[0]
    return last, row["marked"] or 0, row["present"] or 0


# ---------------------------------------------------------------- marks
def get_marks_sheet(cls, section, exam, subject):
    with connect() as con:
        rows = con.execute(
            """SELECT s.student_id, s.roll_no, s.name, m.marks, COALESCE(m.max_marks, 100) AS max_marks
               FROM students s
               LEFT JOIN marks m ON m.student_id = s.student_id AND m.exam = ? AND m.subject = ?
               WHERE s.class = ? AND s.section = ? ORDER BY s.roll_no""",
            (exam, subject, cls, section)).fetchall()
    return [dict(r) for r in rows]


def save_marks(exam, subject, entries, max_marks=100):
    """entries: {student_id: marks or None}; None deletes the entry."""
    with connect() as con:
        for sid, m in entries.items():
            if m is None:
                con.execute("DELETE FROM marks WHERE student_id = ? AND exam = ? AND subject = ?",
                            (sid, exam, subject))
            else:
                con.execute(
                    """INSERT INTO marks (student_id, exam, subject, marks, max_marks) VALUES (?, ?, ?, ?, ?)
                       ON CONFLICT(student_id, exam, subject)
                       DO UPDATE SET marks = excluded.marks, max_marks = excluded.max_marks""",
                    (sid, exam, subject, m, max_marks))


def report_card(student_id):
    """{exam: [(subject, marks, max)]} for one student."""
    with connect() as con:
        rows = con.execute("SELECT exam, subject, marks, max_marks FROM marks WHERE student_id = ?",
                           (student_id,)).fetchall()
    card = {}
    for r in rows:
        card.setdefault(r["exam"], []).append((r["subject"], r["marks"], r["max_marks"]))
    return {e: card[e] for e in EXAMS if e in card}


def subject_averages(cls, section, exam):
    with connect() as con:
        rows = con.execute(
            """SELECT m.subject, ROUND(AVG(m.marks * 100.0 / m.max_marks), 1) AS avg_pct,
                      MAX(m.marks * 100.0 / m.max_marks) AS top
               FROM marks m JOIN students s ON s.student_id = m.student_id
               WHERE s.class = ? AND s.section = ? AND m.exam = ?
               GROUP BY m.subject""", (cls, section, exam)).fetchall()
    return [dict(r) for r in rows]


def toppers(exam, cls=None, section=None, limit=10):
    sql = """SELECT s.student_id, s.name, s.class, s.section, s.roll_no,
                    ROUND(SUM(m.marks) * 100.0 / SUM(m.max_marks), 2) AS pct
             FROM students s JOIN marks m ON m.student_id = s.student_id
             WHERE m.exam = ?"""
    args = [exam]
    if cls:
        sql += " AND s.class = ?"
        args.append(cls)
    if section:
        sql += " AND s.section = ?"
        args.append(section)
    sql += " GROUP BY s.student_id ORDER BY pct DESC LIMIT ?"
    args.append(limit)
    with connect() as con:
        return [dict(r) for r in con.execute(sql, args)]


# ---------------------------------------------------------------- dashboard stats
def stats():
    with connect() as con:
        q = lambda sql: con.execute(sql).fetchone()[0]
        return {
            "students": q("SELECT COUNT(*) FROM students"),
            "boys": q("SELECT COUNT(*) FROM students WHERE gender = 'Male'"),
            "girls": q("SELECT COUNT(*) FROM students WHERE gender = 'Female'"),
            "classes": q("SELECT COUNT(DISTINCT class || section) FROM students"),
            "avg_pct": q("SELECT ROUND(AVG(marks * 100.0 / max_marks), 1) FROM marks") or 0,
        }


def class_strength():
    with connect() as con:
        rows = con.execute("SELECT class, COUNT(*) AS n FROM students GROUP BY class").fetchall()
    d = {r["class"]: r["n"] for r in rows}
    return [(c, d[c]) for c in CLASSES if c in d]


# ---------------------------------------------------------------- CSV (pandas)
def export_students_csv(path):
    with connect() as con:
        df = pd.read_sql_query("SELECT * FROM students", con)
    df.to_csv(path, index=False)
    return len(df)


def export_marks_csv(path):
    with connect() as con:
        df = pd.read_sql_query(
            """SELECT s.adm_no, s.name, s.class, s.section, m.exam, m.subject, m.marks, m.max_marks
               FROM marks m JOIN students s ON s.student_id = m.student_id""", con)
    # pivot: one row per student per exam, one column per subject
    wide = df.pivot_table(index=["adm_no", "name", "class", "section", "exam"],
                          columns="subject", values="marks").reset_index()
    wide.to_csv(path, index=False)
    return len(wide)


TEMPLATE_COLUMNS = ["adm_no", "name", "gender", "dob", "class", "section", "roll_no",
                    "guardian", "phone", "address", "admission_date"]


def write_add_template(path):
    pd.DataFrame([
        ["", "Riya Shah", "Female", "2015-04-12", "V", "A", 1, "Mehul Shah", "9876543210",
         "12, Paldi, Ahmedabad", "2026-06-10"],
        ["", "Aarav Patel", "Male", "2009-08-30", "XI", "Commerce", 5, "Nirav Patel", "9123456780",
         "4, Vasna, Ahmedabad", "2026-06-10"],
    ], columns=TEMPLATE_COLUMNS).to_csv(path, index=False)


def write_remove_template(path):
    pd.DataFrame({"adm_no": ["CNS1001", "CNS1002"]}).to_csv(path, index=False)


def _read_csv(path):
    df = pd.read_csv(path, dtype=str).fillna("")
    df.columns = [c.strip().lower() for c in df.columns]
    return df.apply(lambda col: col.str.strip())


def import_students_csv(path):
    """Adds students from a CSV. Returns (added, skipped, problems).
    adm_no may be blank: a new admission number is then given automatically.
    Rows whose adm_no already exists, or with invalid data, are skipped."""
    df = _read_csv(path)
    missing = {"name", "gender", "class", "section"} - set(df.columns)
    if missing:
        raise ValueError("CSV is missing columns: " + ", ".join(sorted(missing)))
    with connect() as con:
        existing = {r[0] for r in con.execute("SELECT adm_no FROM students")}
    added, skipped, problems = 0, 0, []
    next_no = int(next_adm_no()[3:])
    con = connect()                                    # one transaction for the whole file
    for i, row in df.iterrows():
        line = i + 2                                   # row 1 is the header
        data = {f: (row[f] if f in df.columns and row[f] != "" else None) for f in STUDENT_FIELDS}
        data["class"] = (data["class"] or "").upper()
        if data["section"] and data["class"] not in SENIOR:
            data["section"] = data["section"].upper()
        elif data["section"]:
            data["section"] = data["section"].title()
        if data["gender"]:
            data["gender"] = data["gender"].title()
        err = None
        if not data["name"]:
            err = "name is empty"
        elif data["gender"] not in ("Male", "Female", "Other"):
            err = "gender must be Male, Female or Other"
        else:
            err = check_class_section(data["class"], data["section"])
        if not err and data["roll_no"] and not str(data["roll_no"]).isdigit():
            err = "roll_no must be a number"
        if not err and data["adm_no"] in existing:
            err = f"admission no {data['adm_no']} already exists"
        if err:
            skipped += 1
            problems.append(f"Row {line} ({row.get('name', '')}): {err}")
            continue
        if not data["adm_no"]:
            while f"CNS{next_no}" in existing:
                next_no += 1
            data["adm_no"] = f"CNS{next_no}"
        if not data["admission_date"]:
            data["admission_date"] = date.today().isoformat()
        add_student(data, con)
        existing.add(data["adm_no"])
        added += 1
    con.commit()
    con.close()
    return added, skipped, problems


def find_students_for_removal(path):
    """Reads a CSV with an adm_no column. Returns (students found, adm_nos not found)."""
    df = _read_csv(path)
    if "adm_no" not in df.columns:
        raise ValueError("CSV must have an 'adm_no' column.")
    wanted = [a.upper() for a in df["adm_no"] if a]
    with connect() as con:
        found = [dict(r) for r in con.execute(
            f"SELECT * FROM students WHERE UPPER(adm_no) IN ({','.join('?' * len(wanted))})", wanted)] if wanted else []
    found_ids = {s["adm_no"].upper() for s in found}
    return found, [a for a in wanted if a not in found_ids]


def delete_students(student_ids):
    with connect() as con:
        con.executemany("DELETE FROM students WHERE student_id = ?", [(i,) for i in student_ids])
    return len(student_ids)


# ---------------------------------------------------------------- sample data
FIRST_M = ["Aarav", "Vivaan", "Aditya", "Krish", "Arjun", "Dhruv", "Kabir", "Harsh", "Yash",
           "Parth", "Rohan", "Jay", "Dev", "Meet", "Neel", "Om", "Rudra", "Shaurya"]
FIRST_F = ["Diya", "Ananya", "Isha", "Khushi", "Riya", "Saanvi", "Kavya", "Prisha", "Hetvi",
           "Mahi", "Nidhi", "Pooja", "Tanvi", "Zara", "Aanya", "Jiya", "Krisha", "Vidhi"]
LAST = ["Patel", "Shah", "Mehta", "Desai", "Joshi", "Trivedi", "Modi", "Chaudhari", "Pandya",
        "Parikh", "Bhatt", "Vyas", "Rao", "Iyer", "Gupta", "Sharma", "Dave", "Thakkar"]
AREAS = ["Vasna", "Paldi", "Navrangpura", "Satellite", "Bopal", "Maninagar", "Naranpura"]


def seed_sample_data(seed=7):
    """Assumed data for demonstration (like the sample project's assumed sales data)."""
    rnd = random.Random(seed)
    plan = [(c, s, stream_of(c, s)) for c in CLASSES for s in sections_for(c)]
    adm = 1001
    ids_by_class = {}
    for cls, sec, stream in plan:
        age = CLASSES.index(cls) + 10
        people = []
        for _ in range(rnd.randint(8, 12)):
            g = rnd.choice(["Male", "Female"])
            first = rnd.choice(FIRST_M if g == "Male" else FIRST_F)
            last = rnd.choice(LAST)
            people.append((f"{first} {last}", g, last))
        people.sort()
        for roll, (name, g, last) in enumerate(people, 1):
            dob = date(2026 - age, 1, 1) + timedelta(days=rnd.randint(0, 364))
            sid = add_student({
                "adm_no": f"CNS{adm}", "name": name, "gender": g, "dob": dob.isoformat(),
                "class": cls, "section": sec, "stream": stream, "roll_no": roll,
                "guardian": f"{rnd.choice(FIRST_M)} {last}",
                "phone": f"9{rnd.randint(100000000, 999999999)}",
                "address": f"{rnd.randint(1, 120)}, {rnd.choice(AREAS)}, Ahmedabad",
                "admission_date": f"{2026 - age + 5 + rnd.randint(0, 3)}-06-{rnd.randint(1, 20):02d}",
            })
            ids_by_class.setdefault((cls, sec, stream), []).append(sid)
            adm += 1

    # 20 school days of attendance
    days, d = [], date(2026, 11, 26)
    while len(days) < 20:
        if d.weekday() < 6:
            days.append(d.isoformat())
        d -= timedelta(days=1)
    with connect() as con:
        for (cls, sec, stream), ids in ids_by_class.items():
            regularity = {sid: rnd.uniform(0.75, 0.98) for sid in ids}
            for day in days:
                for sid in ids:
                    r = rnd.random()
                    st = "P" if r < regularity[sid] else ("L" if r < regularity[sid] + 0.03 else "A")
                    con.execute("INSERT INTO attendance (student_id, att_date, status) VALUES (?, ?, ?)",
                                (sid, day, st))
        # marks for first 3 exams
        for (cls, sec, stream), ids in ids_by_class.items():
            for sid in ids:
                ability = rnd.uniform(45, 92)
                for i, exam in enumerate(EXAMS[:3]):
                    mx = 25 if exam.startswith("Unit") else 80
                    for subj in subjects_for(stream):
                        pct = max(10, min(100, rnd.gauss(ability + i * 2, 9)))
                        con.execute("INSERT INTO marks (student_id, exam, subject, marks, max_marks) "
                                    "VALUES (?, ?, ?, ?, ?)", (sid, exam, subj, round(pct * mx / 100), mx))
