-- =============================================================
-- STUDENT MANAGEMENT SYSTEM - SHETH C.N. ENGLISH MEDIUM SCHOOL
-- Back end: SQL schema (SQLite; also valid MySQL with AUTO_INCREMENT)
-- =============================================================

CREATE TABLE IF NOT EXISTS users (
    username      VARCHAR(30) PRIMARY KEY,
    password_hash VARCHAR(64) NOT NULL,
    role          VARCHAR(10) NOT NULL DEFAULT 'teacher'
);

CREATE TABLE IF NOT EXISTS students (
    student_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    adm_no         VARCHAR(10) UNIQUE NOT NULL,
    name           VARCHAR(50) NOT NULL,
    gender         VARCHAR(6)  NOT NULL,
    dob            DATE,
    class          VARCHAR(4)  NOT NULL,
    section        VARCHAR(12) NOT NULL,   -- A/B for V-X; Science/Commerce/Humanities for XI-XII
    stream         VARCHAR(12),            -- filled automatically from class + division
    roll_no        INTEGER,
    guardian       VARCHAR(50),
    phone          VARCHAR(15),
    address        VARCHAR(100),
    admission_date DATE
);

CREATE TABLE IF NOT EXISTS attendance (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(student_id) ON DELETE CASCADE,
    att_date   DATE NOT NULL,
    status     CHAR(1) NOT NULL CHECK (status IN ('P', 'A', 'L')),
    UNIQUE (student_id, att_date)
);

CREATE TABLE IF NOT EXISTS marks (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id INTEGER NOT NULL REFERENCES students(student_id) ON DELETE CASCADE,
    exam       VARCHAR(20) NOT NULL,
    subject    VARCHAR(30) NOT NULL,
    marks      REAL NOT NULL,
    max_marks  REAL NOT NULL DEFAULT 100,
    UNIQUE (student_id, exam, subject)
);

CREATE INDEX IF NOT EXISTS idx_attendance_date ON attendance(att_date);

-- ---------------- Sample queries used by the project ----------------
-- Class-wise strength
-- SELECT class, section, COUNT(*) AS strength FROM students GROUP BY class, section;

-- Attendance percentage of every student
-- SELECT s.name, ROUND(100.0 * SUM(a.status = 'P') / COUNT(*), 1) AS att_pct
-- FROM students s JOIN attendance a ON a.student_id = s.student_id GROUP BY s.student_id;

-- Subject-wise class average for an exam
-- SELECT subject, ROUND(AVG(marks * 100.0 / max_marks), 1) AS avg_pct
-- FROM marks WHERE exam = 'Half Yearly' GROUP BY subject;

-- Top 5 students of an exam
-- SELECT s.name, ROUND(SUM(m.marks) * 100.0 / SUM(m.max_marks), 2) AS pct
-- FROM students s JOIN marks m ON m.student_id = s.student_id
-- WHERE m.exam = 'Half Yearly' GROUP BY s.student_id ORDER BY pct DESC LIMIT 5;
