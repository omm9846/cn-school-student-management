# Student Management System - Sheth C.N. English Medium School

Class XII Informatics Practices (065) project, 2025-26.

| Layer | Technology | File |
|---|---|---|
| Front end | Python 3 + Tkinter (GUI), Matplotlib (charts) | `app.py` |
| Back end | SQL database (SQLite, built into Python) | `database.py`, `schema.sql`, `school.db` |
| Data files | CSV import/export with pandas | Data & Settings screen |

## How to run (on any Windows PC)

1. **Install Python 3.10 or newer** from https://www.python.org/downloads/.
   On the first installer screen, tick **"Add Python to PATH"**.
2. **Get the project**: on GitHub click **Code > Download ZIP** and unzip it, or run
   `git clone <repository link>`.
3. **Double-click `run.bat`.** The first time, it installs the libraries it needs
   (pandas, matplotlib, Pillow; needs internet once), then opens the app.
4. Log in with **admin / admin123** and change the password under Data & Settings.

On the first run, `school.db` is created and filled with sample data (179 students in all 18 divisions,
20 days of attendance, 3 exams of marks). To start with an empty school, delete `school.db`, open the app,
and delete the sample students (or remove them with a CSV file).

**Moving real data to another PC:** copy `school.db` into the project folder on the new PC
(or use Data & Settings > Backup and rename the backup file to `school.db`).

**Mac / Linux:** install Python 3, then run `pip3 install -r requirements.txt` and `python3 app.py`.
On Linux you may also need `sudo apt install python3-tk`.

## Classes and divisions

| Standard | Divisions | Subjects |
|---|---|---|
| V to X | A, B | English, Hindi, Mathematics, Science, Social Science |
| XI, XII | Science, Commerce, Humanities | Set automatically by the division (e.g. Commerce: Accountancy, Business Studies, Economics, IP, English) |

## Adding / removing students with a CSV file

Buttons are on the **Students** screen and on **Data & Settings** (which also has "Download template").
Ready-made templates are in `csv_templates/`; open them in Excel, fill in, and save as CSV.

- **Add via CSV**: columns `name, gender, class, section` are required; `adm_no` (leave blank for automatic), `dob, roll_no,
  guardian, phone, address, admission_date` are optional. Invalid rows (wrong division for the class, duplicate
  admission no, missing gender...) are skipped and listed with the row number.
- **Remove via CSV**: one column `adm_no`. The app shows exactly who will be removed and asks for confirmation;
  their attendance and marks are deleted too.

## Features

- **Login** with a hashed (SHA-256) password.
- **Dashboard**: total students, boys/girls, sections, latest attendance %, average marks, class-strength chart, top 5.
- **Students**: add / edit / delete / search (by name, admission no or phone) / filter by class and section, with
  form validation (required fields, correct division for the class, 10-digit phone, dates). Opens a printable-style **report card**.
- **Attendance**: pick class, section and date, mark Present / Absent / Leave (double-click or buttons), and see each student's overall %.
- **Marks**: spreadsheet-style entry per class, exam and subject, with automatic percentage and CBSE grade (A1-E),
  class average, highest, lowest and fail count.
- **Reports & Charts** (Matplotlib): class strength (bar), gender ratio (pie), subject-wise average (bar),
  attendance % with the 75% line (bar), toppers (horizontal bar), student progress (line), marks distribution
  (histogram). Any chart can be saved as PNG.
- **Data & Settings**: export students / marks to CSV (pandas `pivot_table`), import students from CSV, back up the database, change password.

## Database tables

- `users(username, password_hash, role)`
- `students(student_id, adm_no, name, gender, dob, class, section, stream, roll_no, guardian, phone, address, admission_date)`
- `attendance(id, student_id, att_date, status)`: status is P, A or L; one row per student per day
- `marks(id, student_id, exam, subject, marks, max_marks)`: one row per student per exam per subject

`attendance` and `marks` reference `students` with `ON DELETE CASCADE`. Sample SQL queries are listed at the end of `schema.sql`.

## Screenshots

See the `screenshots/` folder (for the "Screenshots of input/output" section of the project file).

## Project file (PDF)

The complete IP project file is in `project_report/IP Project - Student Management System.pdf`.
To rebuild it after changes (needs Microsoft Edge): `python project_report/build_report.py`.

## Authors and license

Made by **Om Soni** and **Vihan Shah**, Class XII, Sheth C.N. English Medium School (2025-26).
Code released under the MIT License (see `LICENSE`). The school name, logo and certificate page belong to the school.
