"""
Student Record and Academic Management System
Course: Computational Thinking and Basic Programming (B.Tech AI & Data Science)
Stack: Python 3, Flask, SQLite3
"""

import sqlite3
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)
DATABASE = "academic_records.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn


def init_db():
    conn = get_db_connection()
    with open("schema.sql", "r", encoding="utf-8") as f:
        conn.executescript(f.read())

    count = conn.execute("SELECT COUNT(*) FROM students").fetchone()[0]
    if count == 0:
        conn.executemany(
            "INSERT INTO subjects (code, name, department, semester, max_marks) VALUES (?, ?, ?, ?, ?)",
            [
                ("CT101", "Computational Thinking & Basic Programming", "B.Tech AI & Data Science", 1, 100),
                ("MA102", "Linear Algebra & Calculus", "B.Tech AI & Data Science", 1, 100),
                ("PY103", "Python Programming Laboratory", "B.Tech AI & Data Science", 1, 100),
            ],
        )
        conn.executemany(
            "INSERT INTO students (roll_number, full_name, department, semester, email) VALUES (?, ?, ?, ?, ?)",
            [
                ("AIDS2601", "Aarav Sharma", "B.Tech AI & Data Science", 1, "aarav.sharma@campus.edu"),
                ("AIDS2602", "Diya Deshmukh", "B.Tech AI & Data Science", 1, "diya.deshmukh@campus.edu"),
                ("AIDS2603", "Rohan Kulkarni", "B.Tech AI & Data Science", 1, "rohan.kulkarni@campus.edu"),
            ],
        )
        conn.executemany(
            "INSERT INTO marks (student_id, subject_id, marks_obtained, max_marks) VALUES (?, ?, ?, ?)",
            [
                (1, 1, 94, 100), (1, 2, 91, 100), (1, 3, 96, 100),
                (2, 1, 86, 100), (2, 2, 82, 100), (2, 3, 89, 100),
                (3, 1, 64, 100), (3, 2, 58, 100), (3, 3, 67, 100),
            ],
        )
        conn.executemany(
            "INSERT INTO attendance (student_id, subject_id, total_classes, attended_classes) VALUES (?, ?, ?, ?)",
            [
                (1, 1, 40, 38), (2, 1, 40, 35), (3, 1, 40, 28),
            ],
        )
    conn.commit()
    conn.close()


# --- Computational Thinking Algorithms ---

def calculate_percentage(obtained: float, maximum: float) -> float:
    """Compute rounded percentage while guarding against division by zero."""
    if maximum <= 0:
        return 0.0
    return round((obtained / maximum) * 100.0, 2)


def assign_grade(percentage: float, has_records: bool = True) -> str:
    """Assign academic grade using multi-branch conditional selection."""
    if not has_records:
        return "N/A"
    if percentage >= 90:
        return "O"
    elif percentage >= 80:
        return "A+"
    elif percentage >= 70:
        return "A"
    elif percentage >= 60:
        return "B+"
    elif percentage >= 50:
        return "B"
    elif percentage >= 40:
        return "C"
    return "F"


def evaluate_pass_fail(subject_percentages: list[float], overall_pct: float) -> str:
    """A student passes only if every subject and overall average are >= 40%."""
    if not subject_percentages:
        return "Pending"
    if all(pct >= 40.0 for pct in subject_percentages) and overall_pct >= 40.0:
        return "Pass"
    return "Fail"


def evaluate_attendance_status(attended: int, total: int) -> tuple[float, str]:
    """Determine attendance percentage and exam eligibility status."""
    if total <= 0:
        return 0.0, "No Records"
    pct = round((attended / total) * 100.0, 2)
    if pct >= 75.0:
        return pct, "Eligible"
    elif pct >= 65.0:
        return pct, "Warning"
    return pct, "Detained"


# --- Routes ---

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/subjects", methods=["GET"])
def list_subjects():
    conn = get_db_connection()
    rows = conn.execute("SELECT * FROM subjects ORDER BY code ASC").fetchall()
    conn.close()
    return jsonify([dict(r) for r in rows])


@app.route("/api/students", methods=["GET"])
def list_students():
    search = request.args.get("search", "").strip().lower()
    conn = get_db_connection()
    students = [dict(r) for r in conn.execute("SELECT * FROM students ORDER BY id DESC").fetchall()]

    enriched = []
    for st in students:
        if search and search not in st["full_name"].lower() and search not in st["roll_number"].lower():
            continue
        marks_rows = conn.execute(
            "SELECT marks_obtained, max_marks FROM marks WHERE student_id = ?", (st["id"],)
        ).fetchall()
        sub_pcts = [calculate_percentage(m["marks_obtained"], m["max_marks"]) for m in marks_rows]
        tot_obt = sum(m["marks_obtained"] for m in marks_rows)
        tot_max = sum(m["max_marks"] for m in marks_rows)
        pct = calculate_percentage(tot_obt, tot_max)

        att_rows = conn.execute(
            "SELECT attended_classes, total_classes FROM attendance WHERE student_id = ?", (st["id"],)
        ).fetchall()
        att_done = sum(a["attended_classes"] for a in att_rows)
        att_total = sum(a["total_classes"] for a in att_rows)
        att_pct, att_status = evaluate_attendance_status(att_done, att_total)

        st["percentage"] = pct
        st["grade"] = assign_grade(pct, len(marks_rows) > 0)
        st["result_status"] = evaluate_pass_fail(sub_pcts, pct)
        st["attendance_percentage"] = att_pct
        st["attendance_status"] = att_status
        enriched.append(st)

    conn.close()
    return jsonify(enriched)


@app.route("/api/students", methods=["POST"])
def add_student():
    data = request.get_json(silent=True) or {}
    roll_number = str(data.get("roll_number", "")).strip().upper()
    full_name = str(data.get("full_name", "")).strip()
    department = str(data.get("department", "")).strip()
    semester = int(data.get("semester", 1))
    email = str(data.get("email", "")).strip().lower()

    if not roll_number or not full_name or not department or "@" not in email:
        return jsonify({"error": "Invalid student details provided."}), 400

    conn = get_db_connection()
    try:
        cur = conn.execute(
            "INSERT INTO students (roll_number, full_name, department, semester, email) VALUES (?, ?, ?, ?, ?)",
            (roll_number, full_name, department, semester, email),
        )
        conn.commit()
        return jsonify({"id": cur.lastrowid, "roll_number": roll_number}), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Roll number already exists."}), 409
    finally:
        conn.close()


@app.route("/api/students/<int:student_id>", methods=["DELETE"])
def delete_student(student_id: int):
    conn = get_db_connection()
    cur = conn.execute("DELETE FROM students WHERE id = ?", (student_id,))
    conn.commit()
    conn.close()
    if cur.rowcount == 0:
        return jsonify({"error": "Student not found."}), 404
    return jsonify({"deleted": True})


@app.route("/api/marks", methods=["POST"])
def record_marks():
    data = request.get_json(silent=True) or {}
    student_id = int(data.get("student_id", 0))
    subject_id = int(data.get("subject_id", 0))
    marks_obtained = float(data.get("marks_obtained", -1))
    max_marks = float(data.get("max_marks", 100))

    if max_marks <= 0 or marks_obtained < 0 or marks_obtained > max_marks:
        return jsonify({"error": "Marks must be between 0 and max_marks."}), 400

    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO marks (student_id, subject_id, marks_obtained, max_marks)
        VALUES (?, ?, ?, ?)
        ON CONFLICT (student_id, subject_id)
        DO UPDATE SET marks_obtained = excluded.marks_obtained, max_marks = excluded.max_marks
        """,
        (student_id, subject_id, marks_obtained, max_marks),
    )
    conn.commit()
    conn.close()

    pct = calculate_percentage(marks_obtained, max_marks)
    return jsonify({"percentage": pct, "grade": assign_grade(pct)}), 201


@app.route("/api/attendance", methods=["POST"])
def record_attendance():
    data = request.get_json(silent=True) or {}
    student_id = int(data.get("student_id", 0))
    subject_id = int(data.get("subject_id", 0))
    total_classes = int(data.get("total_classes", 0))
    attended_classes = int(data.get("attended_classes", -1))

    if total_classes <= 0 or attended_classes < 0 or attended_classes > total_classes:
        return jsonify({"error": "Attended classes must be between 0 and total_classes."}), 400

    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO attendance (student_id, subject_id, total_classes, attended_classes)
        VALUES (?, ?, ?, ?)
        ON CONFLICT (student_id, subject_id)
        DO UPDATE SET total_classes = excluded.total_classes, attended_classes = excluded.attended_classes
        """,
        (student_id, subject_id, total_classes, attended_classes),
    )
    conn.commit()
    conn.close()

    pct, status = evaluate_attendance_status(attended_classes, total_classes)
    return jsonify({"percentage": pct, "status": status}), 201


if __name__ == "__main__":
    init_db()
    app.run(debug=True, port=5000)
