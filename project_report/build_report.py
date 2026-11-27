"""
Builds the IP project file (PDF) for the Student Management System.

  python project_report/build_report.py

Writes project_report/report.html, prints it to PDF with Microsoft Edge, then inserts the
school's certificate page (certificate_page.pdf) as page 3.
"""
import html
import inspect
import os
import sqlite3
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
import app  # noqa: E402
import database as db  # noqa: E402

CERT_PDF = os.path.join(HERE, "certificate_page.pdf")   # school certificate page (page 3)
EDGE = next((p for p in (r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
                         r"C:\Program Files\Microsoft\Edge\Application\msedge.exe")
             if os.path.exists(p)), "msedge")
OUT_HTML = os.path.join(HERE, "report.html")
TMP_PDF = os.path.join(HERE, "_body.pdf")
OUT_PDF = os.path.join(HERE, "IP Project - Student Management System.pdf")

MEMBERS = ["OM SONI", "VIHAN SHAH"]
CLASS = "XII COMMERCE"
YEAR = "2025-26"


def esc(s):
    return html.escape(str(s))


def code(src, lang=""):
    return f'<pre class="code">{esc(src.rstrip())}</pre>'


def src(obj):
    return inspect.getsource(obj)


def query(sql, args=()):
    con = sqlite3.connect(db.DB_FILE)
    cur = con.execute(sql, args)
    cols = [d[0] for d in cur.description]
    rows = cur.fetchall()
    con.close()
    return cols, rows


def table(cols, rows, num_right=True):
    head = "".join(f"<th>{esc(c)}</th>" for c in cols)
    body = ""
    for r in rows:
        body += "<tr>" + "".join(
            f'<td class="{"n" if num_right and isinstance(v, (int, float)) else ""}">'
            f'{esc(f"{v:g}" if isinstance(v, float) else v)}</td>' for v in r) + "</tr>"
    return f'<table class="data"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table>'


def sql_block(title, sql, args=(), note=""):
    cols, rows = query(sql, args)
    shown = sql
    for a in args:
        shown = shown.replace("?", f"'{a}'", 1)
    return (f'<div class="q"><h3>{esc(title)}</h3>{code(shown.strip())}'
            f'<p class="label">Output:</p>{table(cols, rows)}'
            + (f'<p class="note">{note}</p>' if note else "") + "</div>")


def img(name, caption, width="100%"):
    return (f'<figure><img src="img/{name}.png" style="width:{width}">'
            f'<figcaption>{esc(caption)}</figcaption></figure>')


def head_lines(path, n):
    with open(path, encoding="utf-8") as f:
        return "".join(f.readlines()[:n])


# ------------------------------------------------------------------ pages
def cover():
    members = "".join(f"<div>{m}</div>" for m in MEMBERS)
    return f"""
<section class="cover">
  <img class="logo" src="../assets/logo.jpg">
  <h1 class="deco">Sheth C.N. English Medium School</h1>
  <div class="cv-row"><span class="deco u">Topic :</span>
    <span class="big">STUDENT MANAGEMENT SYSTEM</span></div>
  <div class="cv-sub">A Python (Tkinter) + SQL application to manage students, attendance,
    marks and report cards of Sheth C.N. English Medium School</div>
  <div class="cv-row top"><span class="deco u">Group Member's Names :</span>
    <span class="big members">{members}</span></div>
  <div class="cv-row"><span class="deco u">Class :</span> <span class="big">{CLASS}</span></div>
  <div class="cv-row"><span class="deco u">Year :</span> <span class="big">{YEAR}</span></div>
  <div class="cv-row"><span class="deco u">Subject :</span>
    <span class="big">INFORMATICS PRACTICES (065)</span></div>
</section>"""


INDEX = ["CERTIFICATE", "ACKNOWLEDGEMENT", "INFORMATION ON PYTHON", "INFORMATION ON SQL",
         "INFORMATION ON MATPLOTLIB", "COMPUTER CONFIGURATION", "FRONT END AND BACK END OF THE SOFTWARE",
         "EXPLANATION OF TOPIC", "SCREENSHOTS OF INPUT", "SCREENSHOTS OF OUTPUTS",
         "INPUT OF DATA STORAGE", "OUTPUT OF DATA STORAGE", "BIBLIOGRAPHY"]


def index_page():
    items = "".join(f"<li>{t}</li>" for t in INDEX)
    return f'<section class="page"><h1 class="deco center">Index</h1><ol class="index">{items}</ol></section>'


def acknowledgement():
    return """
<section class="page ack">
  <h1 class="deco center">Acknowledgement</h1>
  <p>I would like to extend my sincere gratitude to the Director of Sheth C.N. English Medium School,
  Ms. Rita Mukherjee, and the Principal, Dr. Shilpa Kulkarni, for giving me the golden opportunity to do
  this project on the <b>Student Management System</b>.</p>
  <p>I would also like to thank the subject teacher, Ms. Kunjal Modi, for providing guidance and support
  in finishing this project.</p>
  <p>I would also like to thank my parents and friends for their kind cooperation and help, without which
  this project would not have been completed.</p>
</section>"""


def python_info():
    return """
<section class="page">
<h1>Information on Python</h1>
<h2>1. What is Python?</h2>
<p>Python is a <b>high-level, general-purpose programming language</b> used for software development,
data analysis, web development, artificial intelligence and automation. It was created by
<b>Guido van Rossum</b> and first released in <b>1991</b>. Python is known for its <b>simple syntax</b>,
which makes programs easy to read, write and understand.</p>
<p>In this project Python is the <b>front end</b>: it draws the windows of the Student Management System,
checks what the user types, sends SQL commands to the database and draws graphs.</p>

<h2>2. Features of Python</h2>
<ul>
<li><b>Easy to learn and use</b>: fewer lines of code than C or Java.</li>
<li><b>High-level</b>: the programmer does not manage memory or hardware.</li>
<li><b>Interpreted</b>: code runs line by line, which makes errors easy to find.</li>
<li><b>Free and open source</b>: anyone can download and use it.</li>
<li><b>Portable</b>: the same program runs on Windows, Linux and macOS.</li>
<li><b>Large standard library</b>: modules for GUIs (tkinter), databases (sqlite3), files (csv) and more.</li>
</ul>

<h2>3. Applications of Python</h2>
<ul><li>Web development (Django, Flask)</li><li>Data science and data analysis (pandas)</li>
<li>Artificial intelligence and machine learning</li><li>Desktop applications (tkinter)</li>
<li>Automation and scripting</li><li>School, college and office management systems</li></ul>

<h2>4. Basic structure of a Python program</h2>
<ol><li>Importing libraries</li><li>Declaring variables</li><li>Processing data</li><li>Displaying output</li></ol>
<pre class="code">marks = 68
max_marks = 80
percent = marks * 100 / max_marks
print("Percentage is:", percent)        # Percentage is: 85.0</pre>

<h2>5. Variables and data types</h2>
<table class="data"><thead><tr><th>Data type</th><th>Description</th><th>Example in this project</th></tr></thead><tbody>
<tr><td>int</td><td>Whole numbers</td><td>roll_no = 12</td></tr>
<tr><td>float</td><td>Decimal numbers</td><td>pct = 85.5</td></tr>
<tr><td>str</td><td>Text</td><td>name = "Riya Shah"</td></tr>
<tr><td>bool</td><td>True / False</td><td>is_new = True</td></tr>
<tr><td>list</td><td>Ordered collection</td><td>CLASSES = ["V", "VI", ..., "XII"]</td></tr>
<tr><td>dict</td><td>Key : value pairs</td><td>statuses = {12: "P", 13: "A"}</td></tr>
<tr><td>tuple</td><td>Fixed collection</td><td>SENIOR = ("XI", "XII")</td></tr>
</tbody></table>

<h2>6. Operators</h2>
<ul><li>Arithmetic: <code>+ - * / // %</code>, e.g. <code>pct = 100 * got / total</code></li>
<li>Comparison: <code>== != &gt; &lt; &gt;= &lt;=</code>, e.g. <code>if pct &gt;= 33</code></li>
<li>Logical: <code>and or not</code></li>
<li>Membership: <code>in</code>, e.g. <code>if cls in SENIOR</code></li></ul>

<h2>7. Control statements</h2>
<p><b>Conditional statements</b> (if / elif / else) are used, for example, to give the CBSE grade:</p>
<pre class="code">if pct &gt;= 91:
    grade = "A1"
elif pct &gt;= 81:
    grade = "A2"
...
else:
    grade = "E"</pre>
<p><b>Loops</b> (for / while) are used to go through every student of a class, every row of a CSV file and
every subject of an exam.</p>

<h2>8. Functions</h2>
<p>A function is a block of code that performs one task. This project uses <b>user-defined functions</b>
such as <code>add_student()</code>, <code>save_attendance()</code>, <code>save_marks()</code>,
<code>toppers()</code> and <code>grade()</code>, and <b>built-in functions</b> such as
<code>print()</code>, <code>len()</code>, <code>int()</code>, <code>float()</code>, <code>round()</code>,
<code>sum()</code>, <code>max()</code>, <code>min()</code>, <code>sorted()</code> and <code>open()</code>.</p>

<h2>9. Libraries (modules) used</h2>
<table class="data"><thead><tr><th>Library</th><th>Use in this project</th></tr></thead><tbody>
<tr><td>tkinter / ttk</td><td>Windows, buttons, forms and tables of the front end</td></tr>
<tr><td>sqlite3</td><td>Connects Python to the SQL database and runs queries</td></tr>
<tr><td>pandas</td><td>Reads and writes CSV files; builds the marks sheet with pivot_table()</td></tr>
<tr><td>matplotlib</td><td>Bar, pie, line and histogram charts</td></tr>
<tr><td>hashlib</td><td>Stores the login password as a SHA-256 hash, not as plain text</td></tr>
<tr><td>datetime</td><td>Today's date, checking that dates are valid</td></tr>
<tr><td>PIL (Pillow)</td><td>Shows the school logo inside the windows</td></tr>
<tr><td>re, shutil, os</td><td>Phone number check, database backup, file paths</td></tr>
</tbody></table>

<h2>10. Advantages and limitations</h2>
<p><b>Advantages:</b> simple and readable syntax, fast development, huge library collection, strong
community, ideal for students and professionals.</p>
<p><b>Limitations:</b> slower than compiled languages, not ideal for mobile apps, needs correct indentation.</p>
</section>"""


def sql_info():
    return """
<section class="page">
<h1>Information on SQL (Structured Query Language)</h1>
<h2>1. What is SQL?</h2>
<p>SQL stands for <b>Structured Query Language</b>. It is the standard language used to <b>store, retrieve,
manage and manipulate data</b> in a relational database. SQL was developed by <b>IBM</b> in the early 1970s
and is supported by <b>MySQL, Oracle, SQLite, PostgreSQL and Microsoft SQL Server</b>.</p>
<p>This project uses <b>SQLite</b>, a complete SQL database that is built into Python. It needs no separate
server or installation, and the whole database is stored in one file, <code>school.db</code>. The same SQL
works on MySQL with very small changes.</p>

<h2>2. Database and relational database</h2>
<p>A <b>database</b> is an organised collection of data stored electronically. A <b>relational database</b>
stores data in <b>tables</b> made of <b>rows (records)</b> and <b>columns (fields)</b>, and links tables
with common columns called <b>keys</b>.</p>
<p>Our database has four related tables: <b>users</b>, <b>students</b>, <b>attendance</b> and <b>marks</b>.
The attendance and marks tables are linked to students through <code>student_id</code>.</p>

<h2>3. Features of SQL</h2>
<ul><li>Easy to learn, English-like commands</li><li>Works with large amounts of data</li>
<li>Keeps data accurate with constraints</li><li>Retrieves exactly the data needed with queries</li>
<li>Follows the ANSI standard</li></ul>

<h2>4. SQL data types used</h2>
<table class="data"><thead><tr><th>Data type</th><th>Stores</th><th>Columns</th></tr></thead><tbody>
<tr><td>INTEGER</td><td>Whole numbers</td><td>student_id, roll_no</td></tr>
<tr><td>REAL</td><td>Decimal numbers</td><td>marks, max_marks</td></tr>
<tr><td>VARCHAR(n) / CHAR(1)</td><td>Text</td><td>name, class, section, status</td></tr>
<tr><td>DATE</td><td>Dates (YYYY-MM-DD)</td><td>dob, att_date, admission_date</td></tr>
</tbody></table>

<h2>5. SQL commands</h2>
<h3>DDL (Data Definition Language)</h3>
<pre class="code">CREATE TABLE students ( student_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        adm_no VARCHAR(10) UNIQUE NOT NULL, name VARCHAR(50) NOT NULL, ... );
CREATE INDEX idx_attendance_date ON attendance(att_date);
DROP TABLE students;</pre>
<h3>DML (Data Manipulation Language)</h3>
<pre class="code">INSERT INTO students (adm_no, name, gender, class, section)
       VALUES ('CNS1180', 'Aanya Kapoor', 'Female', 'XI', 'Commerce');
UPDATE students SET phone = '9824012345' WHERE adm_no = 'CNS1180';
DELETE FROM students WHERE adm_no = 'CNS1180';</pre>
<h3>DQL (Data Query Language)</h3>
<pre class="code">SELECT name, class, section FROM students WHERE class = 'XII' ORDER BY roll_no;</pre>

<h2>6. Operators and clauses</h2>
<ul><li>Arithmetic: <code>+ - * /</code>, e.g. <code>marks * 100.0 / max_marks</code></li>
<li>Comparison: <code>= &gt; &lt; &gt;= &lt;= &lt;&gt;</code></li>
<li>Logical: <code>AND, OR, NOT</code>; pattern matching: <code>LIKE '%Shah%'</code>; <code>IN (...)</code></li>
<li>Clauses: <code>WHERE, ORDER BY, GROUP BY, LIMIT</code>, and <code>JOIN ... ON</code> to combine tables</li></ul>

<h2>7. Constraints (keep the data correct)</h2>
<ul><li><b>PRIMARY KEY</b>: every student has a unique <code>student_id</code>.</li>
<li><b>UNIQUE</b>: two students cannot share an admission number; a student cannot be marked twice on
the same day; one subject's marks are stored once per exam.</li>
<li><b>NOT NULL</b>: name, gender, class and division must be filled.</li>
<li><b>CHECK</b>: attendance status can only be 'P', 'A' or 'L'.</li>
<li><b>FOREIGN KEY ... ON DELETE CASCADE</b>: when a student is deleted, their attendance and marks
are deleted automatically.</li></ul>

<h2>8. Aggregate functions</h2>
<p><code>COUNT()</code> counts students, <code>SUM()</code> totals marks, <code>AVG()</code> finds class
averages, <code>MAX()</code> / <code>MIN()</code> find the highest and lowest, and <code>ROUND()</code>
rounds percentages.</p>
<pre class="code">SELECT class, COUNT(*) AS strength FROM students GROUP BY class;</pre>

<h2>9. SQL in this project</h2>
<ul><li>Store student details, daily attendance and exam marks</li>
<li>Search students by name, admission number or phone</li>
<li>Calculate attendance percentage, subject averages and toppers</li>
<li>Produce the data for report cards and charts</li></ul>

<h2>10. Advantages and limitations</h2>
<p><b>Advantages:</b> fast retrieval, accurate data, easy management, used in real school, bank and
business systems. <b>Limitations:</b> needs a database setup, complex queries can be hard for beginners.</p>
</section>"""


def matplotlib_info():
    return """
<section class="page">
<h1>Information on Matplotlib</h1>
<h2>1. What is Matplotlib?</h2>
<p>Matplotlib is a popular <b>Python library for data visualization</b>. It converts numbers into
<b>graphs, charts and plots</b>, which makes trends and comparisons easy to see. Its <code>pyplot</code>
module is part of the CBSE Class 12 Informatics Practices syllabus.</p>

<h2>2. Importance of data visualization</h2>
<ul><li>Makes large amounts of data easy to understand</li><li>Shows trends and patterns at a glance</li>
<li>Helps teachers and the principal take decisions (e.g. which subject needs extra classes)</li>
<li>Makes reports and presentations more effective</li></ul>

<h2>3. Installing and importing</h2>
<pre class="code">pip install matplotlib
import matplotlib.pyplot as plt</pre>
<p>Inside the application the charts are drawn on a <code>matplotlib.figure.Figure</code> and shown in the
Tkinter window with <code>FigureCanvasTkAgg</code>, so graphs appear inside the software instead of in
a separate window.</p>

<h2>4. Types of graphs used in this project</h2>
<table class="data"><thead><tr><th>Graph</th><th>Function</th><th>Used to show</th></tr></thead><tbody>
<tr><td>Bar graph</td><td>bar()</td><td>Class-wise strength, subject-wise average, attendance %</td></tr>
<tr><td>Horizontal bar</td><td>barh()</td><td>Top 10 students of an exam</td></tr>
<tr><td>Pie chart</td><td>pie()</td><td>Gender ratio of the school</td></tr>
<tr><td>Line graph</td><td>plot()</td><td>A student's progress across exams</td></tr>
<tr><td>Histogram</td><td>hist()</td><td>Distribution of marks in a class</td></tr>
</tbody></table>

<h2>5. Components of a graph</h2>
<ul><li><b>Title</b>: <code>set_title()</code> / <code>plt.title()</code></li>
<li><b>X-axis and Y-axis labels</b>: <code>xlabel()</code>, <code>ylabel()</code></li>
<li><b>Legend</b>: <code>legend()</code>, e.g. "Pass mark (33%)" or "75% minimum"</li>
<li><b>Reference lines</b>: <code>axhline()</code> draws the 33% pass line and the 75% attendance line</li>
<li><b>Value labels</b>: <code>bar_label()</code> writes the value on top of each bar</li></ul>
<pre class="code">plt.bar(subjects, averages, color="royalblue")
plt.axhline(33, color="red", linestyle="--", label="Pass mark (33%)")
plt.title("Subject-wise average - XII Commerce, Half Yearly")
plt.xlabel("Subject")
plt.ylabel("Average %")
plt.legend()
plt.show()</pre>

<h2>6. Advantages and limitations</h2>
<p><b>Advantages:</b> turns data into pictures, many chart types, charts can be saved as PNG images.
<b>Limitations:</b> limited interactivity, styling takes extra effort, slower for very large data.</p>
</section>"""


def configuration():
    return """
<section class="page">
<h1>Computer Configuration</h1>
<h2>1. Hardware requirements</h2>
<table class="data kv"><tbody>
<tr><td>Processor</td><td>Intel Core i3 or above (or equivalent AMD)</td></tr>
<tr><td>Clock speed</td><td>2.0 GHz or above</td></tr>
<tr><td>RAM</td><td>4 GB or above</td></tr>
<tr><td>Hard disk</td><td>500 MB free space (the database for 1,000+ students is about 15 MB)</td></tr>
<tr><td>Display</td><td>1280 x 720 or higher</td></tr>
<tr><td>Input devices</td><td>Keyboard, mouse</td></tr>
<tr><td>Output devices</td><td>Monitor, printer (optional, for report cards)</td></tr>
</tbody></table>

<h2>2. Software requirements</h2>
<table class="data kv"><tbody>
<tr><td>Operating system</td><td>Windows 10 / Windows 11 / Linux / macOS</td></tr>
<tr><td>Programming language</td><td>Python 3.10 or above</td></tr>
<tr><td>Database</td><td>SQLite 3 (built into Python; MySQL can also be used)</td></tr>
<tr><td>Python libraries</td><td>tkinter, sqlite3, pandas, matplotlib, Pillow, hashlib, csv</td></tr>
<tr><td>Editor / IDE</td><td>IDLE / VS Code / PyCharm (any one)</td></tr>
<tr><td>Other</td><td>MS Excel or any spreadsheet program to open CSV files</td></tr>
</tbody></table>
<p>All the software is free. The libraries are installed with one command:</p>
<pre class="code">pip install pandas matplotlib Pillow</pre>

<h2>3. Why this configuration is suitable</h2>
<ul><li>Python and SQLite need very little memory and run on any school computer.</li>
<li>SQLite needs no server: the whole database is one file that is easy to back up.</li>
<li>Tested with 1,179 students and a full year of data (about 2,60,000 attendance records): every
screen opened in under 0.2 seconds.</li></ul>
</section>"""


def frontend_backend():
    return f"""
<section class="page">
<h1>Front End and Back End of the Software</h1>
<h2>1. Project architecture</h2>
<p>The project follows a <b>two-tier architecture</b>: a Python front end that the user works with, and an
SQL back end where the data is stored.</p>
<div class="arch">
  <div class="box user">USER<br><small>Teacher / office staff</small></div><div class="arrow">&darr;</div>
  <div class="box fe">FRONT END &mdash; Python + Tkinter (<code>app.py</code>)<br>
    <small>Login, Dashboard, Students, Attendance, Marks, Reports &amp; Charts, Data &amp; Settings</small></div>
  <div class="arrow">&darr; function calls &uarr; results</div>
  <div class="box be">BACK END &mdash; SQL database (<code>database.py</code> + <code>school.db</code>)<br>
    <small>Tables: users, students, attendance, marks</small></div>
  <div class="arrow">&darr;</div>
  <div class="box out">OUTPUT<br><small>Tables on screen, report cards, Matplotlib charts, CSV files</small></div>
</div>

<h2>2. Front end (Python + Tkinter)</h2>
<p>The <b>front end</b> is the part of the software the user sees and uses. It is written in Python with
the <b>Tkinter</b> library and is stored in <code>app.py</code>. It is responsible for:</p>
<ul><li>Showing windows, menus, forms, buttons and tables</li>
<li>Checking input before saving (required fields, correct division for the class, 10-digit phone number,
valid dates, marks between 0 and the maximum)</li>
<li>Calling back-end functions to save or fetch data</li>
<li>Calculating percentage and grade, and drawing graphs with Matplotlib</li></ul>
<p>Example: what happens when the <b>Save</b> button on the Attendance screen is pressed:</p>
{code(src(app.AttendancePage.save))}

<h2>3. Back end (SQL database)</h2>
<p>The <b>back end</b> stores the data permanently and answers questions about it. It is the SQL database
<code>school.db</code> together with <code>database.py</code>, which contains every SQL command used by the
software. The front end never writes SQL itself; it only calls these functions.</p>
<ul><li>Creates the tables from <code>schema.sql</code> on the first run</li>
<li>Inserts, updates and deletes students, attendance and marks</li>
<li>Runs queries for searches, percentages, averages and toppers</li>
<li>Imports and exports CSV files with pandas</li></ul>
<p>Example: the back-end function that saves attendance. <code>ON CONFLICT ... DO UPDATE</code> changes the
existing record instead of creating a duplicate if attendance was already taken that day:</p>
{code(src(db.save_attendance))}
<p>Example: the back-end function that finds the toppers of an exam:</p>
{code(src(db.toppers))}
</section>"""


def explanation():
    n = db.stats()
    return f"""
<section class="page">
<h1>Explanation of the Topic</h1>
<h2>About the project</h2>
<p>A school has to keep accurate records of hundreds of students: their personal details, daily attendance
and marks in every exam. Doing this in registers is slow, and calculating percentages, grades, attendance
and toppers by hand leads to mistakes. This project, the <b>Student Management System</b>, is a desktop
application made for <b>Sheth C.N. English Medium School</b> that stores all of this in an SQL database and
produces results, report cards and graphs in seconds.</p>
<p>The school has <b>Standards V to XII</b>. Standards V to X have two divisions, <b>A and B</b>.
Standards XI and XII are divided by stream into <b>Science, Commerce and Humanities</b>, and the
division decides the subjects automatically:</p>
<table class="data"><thead><tr><th>Standard / Division</th><th>Subjects</th></tr></thead><tbody>
<tr><td>V to X (A, B)</td><td>{", ".join(db.SUBJECTS["-"])}</td></tr>
<tr><td>XI, XII Science</td><td>{", ".join(db.SUBJECTS["Science"])}</td></tr>
<tr><td>XI, XII Commerce</td><td>{", ".join(db.SUBJECTS["Commerce"])}</td></tr>
<tr><td>XI, XII Humanities</td><td>{", ".join(db.SUBJECTS["Humanities"])}</td></tr>
</tbody></table>
<p>The sample data used for the screenshots in this file is <b>assumed data for academic purposes</b>:
{n["students"]} students in all 18 divisions, 20 school days of attendance and three exams
(Unit Test 1, Half Yearly, Unit Test 2).</p>

<h2>Modules of the software</h2>
<table class="data"><thead><tr><th>Module</th><th>What it does</th></tr></thead><tbody>
<tr><td>Login</td><td>Only users with the correct username and password can open the software. Passwords are stored as SHA-256 hashes.</td></tr>
<tr><td>Dashboard</td><td>Total students, boys/girls, divisions, latest attendance %, average marks, class-wise strength graph and top 5 students.</td></tr>
<tr><td>Students</td><td>Add, edit, delete and search students; filter by class and division; add or remove many students at once with a CSV file; open a report card.</td></tr>
<tr><td>Attendance</td><td>Choose class, division and date; mark each student Present, Absent or Leave; see each student's overall attendance %.</td></tr>
<tr><td>Marks</td><td>Enter marks of a whole class for one exam and subject in a table; percentage and CBSE grade appear automatically with class average, highest, lowest and number failed.</td></tr>
<tr><td>Report Card</td><td>Subject-wise marks of every exam, total, percentage, grade, attendance and a progress graph.</td></tr>
<tr><td>Reports &amp; Charts</td><td>Seven Matplotlib graphs that can be saved as images.</td></tr>
<tr><td>Data &amp; Settings</td><td>Export students and marks to CSV, import students from CSV, back up the database, change password.</td></tr>
</tbody></table>

<h2>Project blueprint (flow of data)</h2>
<ol>
<li><b>Data entry</b>: students are added one at a time through the form, or many at once from a CSV file.</li>
<li><b>Data storage</b>: every record is saved in the SQL tables of <code>school.db</code>.</li>
<li><b>Daily work</b>: teachers mark attendance and enter exam marks; the database is updated.</li>
<li><b>Processing</b>: SQL queries and Python calculate percentages, grades, averages and toppers.</li>
<li><b>Output</b>: tables on screen, report cards, graphs and CSV files for Excel.</li>
</ol>

<h2>Grading system used (CBSE 8-point scale)</h2>
<table class="data"><thead><tr><th>Percent</th><th>91-100</th><th>81-90</th><th>71-80</th><th>61-70</th><th>51-60</th><th>41-50</th><th>33-40</th><th>Below 33</th></tr></thead>
<tbody><tr><td>Grade</td><td>A1</td><td>A2</td><td>B1</td><td>B2</td><td>C1</td><td>C2</td><td>D</td><td>E</td></tr></tbody></table>
{code(src(db.grade))}

<h2>Files of the project</h2>
<table class="data kv"><tbody>
<tr><td>app.py</td><td>Front end: all windows and screens (Python + Tkinter + Matplotlib)</td></tr>
<tr><td>database.py</td><td>Back end: every SQL command, CSV import/export, grading</td></tr>
<tr><td>schema.sql</td><td>SQL commands that create the four tables</td></tr>
<tr><td>school.db</td><td>The SQLite database file (all stored data)</td></tr>
<tr><td>csv_templates/</td><td>Ready-made CSV files for adding and removing students</td></tr>
<tr><td>assets/logo.jpg</td><td>School logo shown in the software</td></tr>
<tr><td>run.bat</td><td>Double-click to start the software</td></tr>
</tbody></table>

<h2>Important variables</h2>
<ul>
<li><code>CLASSES</code>: list of standards V to XII; <code>SENIOR</code>: tuple ("XI", "XII")</li>
<li><code>JUNIOR_DIVISIONS</code> = ["A", "B"]; <code>STREAMS</code> = ["Science", "Commerce", "Humanities"]</li>
<li><code>EXAMS</code>: Unit Test 1, Half Yearly, Unit Test 2, Pre Board, Annual</li>
<li><code>SUBJECTS</code>: dictionary of subject lists for each stream</li>
<li><code>statuses</code>: dictionary {{student_id: "P"/"A"/"L"}} built on the attendance screen</li>
<li><code>marks</code>, <code>max_marks</code>, <code>pct</code>, <code>grade</code>: used on the marks screen and report card</li>
</ul>

<h2>Important user-defined functions</h2>
<table class="data kv"><tbody>
<tr><td>init_db()</td><td>Creates the tables and the admin login on the first run</td></tr>
<tr><td>check_login(username, password)</td><td>Checks the login details</td></tr>
<tr><td>add_student(), update_student(), delete_student()</td><td>Insert / update / delete a student</td></tr>
<tr><td>search_students(text, cls, section)</td><td>Search and filter students</td></tr>
<tr><td>save_attendance(day, statuses)</td><td>Save a class's attendance for one day</td></tr>
<tr><td>attendance_percent()</td><td>Attendance % of a student or a class</td></tr>
<tr><td>save_marks(exam, subject, entries, max_marks)</td><td>Save marks of a class</td></tr>
<tr><td>report_card(student_id)</td><td>All marks of a student, exam by exam</td></tr>
<tr><td>subject_averages(), toppers(), stats()</td><td>Results for charts and the dashboard</td></tr>
<tr><td>import_students_csv(), find_students_for_removal()</td><td>Add / remove students using CSV files</td></tr>
<tr><td>export_students_csv(), export_marks_csv()</td><td>Save data as CSV files (pandas)</td></tr>
<tr><td>grade(pct)</td><td>Returns the CBSE grade for a percentage</td></tr>
</tbody></table>
</section>"""


def screenshots_input():
    return f"""
<section class="page">
<h1>Screenshots of Input</h1>
{img("login", "1. Login screen: the user enters the username and password", "62%")}
{img("students_add", "2. Adding a new student: the admission number is given automatically; choosing Class XI shows only Science / Commerce / Humanities, and the subjects appear below")}
{img("students_edit", "3. Selecting a student in the list loads the details into the form for editing or deleting")}
{img("attendance", "4. Marking attendance of XII Commerce for a day (Present / Absent / Leave)")}
{img("marks", "5. Entering Half Yearly English marks for XII Commerce: double-click a mark to type it; percentage and grade update automatically")}
{img("data", "6. Data & Settings: export and import CSV files, add or remove students with a CSV file, backup and password")}
</section>"""


def screenshots_output():
    return f"""
<section class="page">
<h1>Screenshots of Outputs</h1>
{img("dashboard", "1. Dashboard: totals, latest attendance, average marks, class-wise strength and top 5 students")}
{img("students_filter", "2. Search result: students of XII Science")}
{img("report_card", "3. Report card of a student with marks, percentage, grade, attendance and progress graph", "80%")}
{img("reports_page", "4. Reports & Charts screen")}
<h2>Graphs produced by the software (Matplotlib)</h2>
<div class="grid2">
{img("chart_strength", "5. Bar graph: number of students in each class")}
{img("chart_gender", "6. Pie chart: gender ratio of the school")}
{img("chart_subject_avg", "7. Bar graph: subject-wise average with the 33% pass line")}
{img("chart_attendance", "8. Bar graph: attendance % of a class; red bars are below 75%")}
{img("chart_toppers", "9. Horizontal bar graph: top 10 students of an exam")}
{img("chart_progress", "10. Line graph: a student's progress across exams")}
{img("chart_histogram", "11. Histogram: distribution of marks in a class")}
</div>
</section>"""


def data_input():
    with open(os.path.join(ROOT, "schema.sql"), encoding="utf-8") as f:
        schema = f.read().split("-- ---------------- Sample queries")[0]
    add_csv = head_lines(os.path.join(ROOT, "csv_templates", "add_students_template.csv"), 10)
    rem_csv = head_lines(os.path.join(ROOT, "csv_templates", "remove_students_template.csv"), 10)
    return f"""
<section class="page">
<h1>Input of Data Storage</h1>
<h2>1. Creating the database tables (schema.sql)</h2>
<p>These SQL commands are run automatically on the first start of the software and create the four tables.</p>
{code(schema)}

<h2>2. Inserting a student (back end)</h2>
{code(src(db.add_student))}

<h2>3. Saving marks (back end)</h2>
{code(src(db.save_marks))}

<h2>4. Adding students with a CSV file</h2>
<p>File <code>add_students_template.csv</code>. A blank <code>adm_no</code> gets the next admission
number automatically. Rows with mistakes are skipped and listed with the row number.</p>
{code(add_csv)}
<h2>5. Removing students with a CSV file</h2>
<p>File <code>remove_students_template.csv</code>. The software shows the list of students that will be
removed and asks for confirmation first.</p>
{code(rem_csv)}
</section>"""


def data_output():
    blocks = [
        sql_block("1. Students of XII Commerce",
                  "SELECT adm_no, name, gender, class, section, roll_no\nFROM students\n"
                  "WHERE class = ? AND section = ?\nORDER BY roll_no;", ("XII", "Commerce")),
        sql_block("2. Class-wise strength",
                  "SELECT class, COUNT(*) AS strength,\n"
                  "       SUM(gender = 'Male') AS boys, SUM(gender = 'Female') AS girls\n"
                  "FROM students GROUP BY class\n"
                  "ORDER BY CASE class WHEN 'V' THEN 5 WHEN 'VI' THEN 6 WHEN 'VII' THEN 7 WHEN 'VIII' THEN 8\n"
                  "         WHEN 'IX' THEN 9 WHEN 'X' THEN 10 WHEN 'XI' THEN 11 ELSE 12 END;"),
        sql_block("3. Attendance percentage of XII Commerce",
                  "SELECT s.roll_no, s.name, COUNT(a.id) AS days, SUM(a.status = 'P') AS present,\n"
                  "       ROUND(100.0 * SUM(a.status = 'P') / COUNT(a.id), 1) AS attendance_pct\n"
                  "FROM students s JOIN attendance a ON a.student_id = s.student_id\n"
                  "WHERE s.class = ? AND s.section = ?\nGROUP BY s.student_id ORDER BY s.roll_no;",
                  ("XII", "Commerce"), "Students below 75% are shown in red on the attendance graph."),
        sql_block("4. Subject-wise average of XII Science, Half Yearly",
                  "SELECT m.subject, ROUND(AVG(m.marks * 100.0 / m.max_marks), 1) AS avg_pct,\n"
                  "       MAX(m.marks) AS highest, MIN(m.marks) AS lowest\n"
                  "FROM marks m JOIN students s ON s.student_id = m.student_id\n"
                  "WHERE s.class = ? AND s.section = ? AND m.exam = ?\nGROUP BY m.subject;",
                  ("XII", "Science", "Half Yearly")),
        sql_block("5. Top 5 students of the school, Half Yearly",
                  "SELECT s.name, s.class, s.section,\n"
                  "       ROUND(SUM(m.marks) * 100.0 / SUM(m.max_marks), 2) AS percent\n"
                  "FROM students s JOIN marks m ON m.student_id = s.student_id\n"
                  "WHERE m.exam = ?\nGROUP BY s.student_id ORDER BY percent DESC LIMIT 5;", ("Half Yearly",)),
    ]
    sid = query("SELECT student_id, name FROM students WHERE class='XII' AND section='Commerce' ORDER BY roll_no LIMIT 1")[1][0]
    blocks.append(sql_block(f"6. All marks of one student ({sid[1]})",
                            "SELECT exam, subject, marks, max_marks,\n"
                            "       ROUND(marks * 100.0 / max_marks, 1) AS percent\n"
                            "FROM marks WHERE student_id = ?\nORDER BY exam, subject;", (sid[0],)))

    # exported CSV files (pandas)
    tmp_s = os.path.join(HERE, "_students.csv")
    tmp_m = os.path.join(HERE, "_marks.csv")
    db.export_students_csv(tmp_s)
    db.export_marks_csv(tmp_m)
    import pandas as pd
    s_head = head_lines(tmp_s, 6)
    md = pd.read_csv(tmp_m)
    md = md[(md["class"] == "XII") & (md["section"] == "Commerce")].dropna(axis=1, how="all").head(5)
    m_head = md.to_csv(index=False, float_format="%g", lineterminator=chr(10))
    os.remove(tmp_s)
    os.remove(tmp_m)
    return f"""
<section class="page">
<h1>Output of Data Storage</h1>
<p>The following SQL queries were run on the project database <code>school.db</code>. The outputs shown are
the actual results returned by the database.</p>
{"".join(blocks)}
<h3>7. Exported file students.csv (first 5 rows)</h3>{code(s_head)}
<h3>8. Exported file marks.csv (pandas pivot_table: one column per subject; rows of XII Commerce shown)</h3>{code(m_head)}
</section>"""


def bibliography():
    return """
<section class="page">
<h1 class="deco">Bibliography</h1>
<ol class="biblio">
<li>Sumita Arora, <i>Informatics Practices</i>, Class XII</li>
<li>www.python.org (Python and Tkinter documentation)</li>
<li>www.sqlite.org (SQLite documentation)</li>
<li>pandas.pydata.org</li>
<li>matplotlib.org</li>
<li>www.geeksforgeeks.org</li>
<li>cbseacademic.nic.in (CBSE grading scheme)</li>
</ol>
</section>"""


CSS = """
@page { size: A4; margin: 18mm 18mm 20mm 18mm; }
@font-face { font-family: Deco; src: local('Algerian'); }
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 11pt; line-height: 1.5; color: #111; }
section { break-before: page; }
section:first-child { break-before: auto; }
.cover { page: cover; text-align: left; }
.cover .logo { display: block; margin: 0 auto 6mm; width: 70mm; }
.deco { font-family: Deco, 'Algerian', serif; font-weight: normal; letter-spacing: .5px; color: #1a237e; }
.cover h1 { text-align: center; font-size: 25pt; margin: 0 0 12mm; }
.cv-row { margin: 6mm 0; font-size: 15pt; }
.cv-row.top { margin-top: 12mm; }
.cv-row .u { text-decoration: underline; font-size: 17pt; margin-right: 3mm; }
.big { font-weight: 600; }
.members { display: inline-block; vertical-align: top; }
.cv-sub { font-size: 11.5pt; color: #444; margin: -3mm 0 0; font-style: italic; }
h1 { font-size: 20pt; color: #1a237e; border-bottom: 2px solid #1a237e; padding-bottom: 2mm; margin: 0 0 5mm; }
h1.deco { border: none; font-size: 30pt; }
h1.center { text-align: center; }
h2 { font-size: 13.5pt; color: #1a237e; margin: 6mm 0 2mm; break-after: avoid; }
h3 { font-size: 11.5pt; margin: 5mm 0 1.5mm; break-after: avoid; }
p { margin: 1.5mm 0 2.5mm; text-align: justify; }
ul, ol { margin: 1mm 0 3mm; padding-left: 7mm; }
li { margin: .8mm 0; }
code { font-family: Consolas, monospace; font-size: 9.8pt; background: #eef1f8; padding: 0 1mm; border-radius: 1mm; }
pre.code { font-family: Consolas, monospace; font-size: 8.7pt; line-height: 1.35; background: #f5f7fb;
           border: 1px solid #d6dbe8; border-left: 3px solid #1a237e; padding: 2.5mm 3mm; white-space: pre-wrap;
           margin: 1.5mm 0 3mm; break-inside: avoid; }
table.data { border-collapse: collapse; width: 100%; margin: 2mm 0 3mm; font-size: 9.8pt; break-inside: avoid; }
table.data th { background: #1a237e; color: white; text-align: left; padding: 1.4mm 2mm; font-weight: 600; }
table.data td { border-bottom: 1px solid #dde1ea; padding: 1.2mm 2mm; vertical-align: top; }
table.data tr:nth-child(even) td { background: #f7f8fc; }
table.data td.n { text-align: right; font-variant-numeric: tabular-nums; }
table.kv td:first-child { font-weight: 600; width: 38%; }
.label { font-weight: 600; margin: 1mm 0 0; }
.q { break-inside: avoid; }
.note { font-size: 9.5pt; color: #555; }
figure { margin: 3mm 0 6mm; text-align: center; break-inside: avoid; }
figure img { border: 1px solid #c9cfdc; }
figcaption { font-size: 9.5pt; color: #333; margin-top: 1.5mm; font-style: italic; }
.grid2 { display: grid; grid-template-columns: 1fr 1fr; gap: 4mm; }
.grid2 figure { margin: 0 0 3mm; }
ol.index { font-size: 15pt; font-weight: 600; line-height: 2.1; margin-top: 8mm; padding-left: 12mm; }
.ack p { font-size: 14pt; line-height: 1.8; margin-bottom: 8mm; }
.ack h1 { margin: 30mm 0 14mm; }
ol.biblio { font-size: 14pt; line-height: 2; }
.arch { text-align: center; margin: 4mm 0; }
.arch .box { display: inline-block; width: 80%; border: 2px solid #1a237e; border-radius: 2mm; padding: 2.5mm;
             font-weight: 600; }
.arch .box small { font-weight: normal; color: #333; }
.arch .fe { background: #e8edfb; } .arch .be { background: #e9f6ee; } .arch .out { background: #fff6e6; }
.arch .arrow { font-size: 13pt; color: #1a237e; margin: 1mm 0; }
"""


def build():
    db.init_db()
    pages = [cover(), index_page(), acknowledgement(), python_info(), sql_info(), matplotlib_info(),
             configuration(), frontend_backend(), explanation(), screenshots_input(), screenshots_output(),
             data_input(), data_output(), bibliography()]
    doc = f"""<!doctype html><html><head><meta charset="utf-8">
<title>Student Management System - IP Project</title><style>{CSS}</style></head>
<body>{"".join(pages)}</body></html>"""
    with open(OUT_HTML, "w", encoding="utf-8") as f:
        f.write(doc)

    subprocess.run([EDGE, "--headless", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={TMP_PDF}", "file:///" + OUT_HTML.replace("\\", "/")],
                   check=True, capture_output=True, timeout=180)

    from pypdf import PdfReader, PdfWriter
    body = PdfReader(TMP_PDF)
    writer = PdfWriter()
    writer.add_page(body.pages[0])                      # cover
    writer.add_page(body.pages[1])                      # index
    if os.path.exists(CERT_PDF):
        writer.add_page(PdfReader(CERT_PDF).pages[0])   # school's certificate page
    for p in body.pages[2:]:
        writer.add_page(p)
    writer.add_metadata({"/Title": "Student Management System - IP Project 2025-26"})
    with open(OUT_PDF, "wb") as f:
        writer.write(f)
    os.remove(TMP_PDF)
    print(f"{len(writer.pages)} pages -> {OUT_PDF}")


if __name__ == "__main__":
    build()
