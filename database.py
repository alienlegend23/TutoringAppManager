# this is the only file allowed to run and edit SQL because main.py is not allowed to for security
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent #treating the file path as an object and leading us to the parent folder everytime
DB_PATH = BASE_DIR / "Tutoring.db"
SCHEMA_PATH = BASE_DIR / "tables.sql" #the backlash is overloaded to concatenate the strinngs of the parent path to the actual file

#creating a new connection to the server on every call 
def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db() -> None:
    schema_sql = SCHEMA_PATH.read_text(encoding="utf-8")
    with get_connection() as conn:
        conn.executescript(schema_sql)

# our CRUD features starting with the create 
def create_student(
    full_name: str,
    grade: str,
    subject: str,
    hourly_rate: float,
    notes: str = "",#these calues after the variable are just guidance on the data format but are not enforced by the interpreter 
) -> dict:
    with get_connection() as conn:
        curser = conn.execute(
            """
            INSERT INTO students (full_name, grade, subject, hourly_rate, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (full_name, grade, subject, hourly_rate, notes)
        )
        new_id = curser.lastrowid
        row = conn.execute(
            "SELECT * FROM students WHERE id = ?",
            (new_id,),
        ).fetchone()
        return dict(row) #this is calling on the matching id out of the curser because we are using conn.row_factory so. then each sqlite.Row is a single row with 7 keys and 7 values

# firstly we are going to read the entire student table 
def get_all_students() -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT * FROM students ORDER BY id ASC"
        ).fetchall()
        result = []
        for row in rows:
            result.append(dict(row))
        return result

# reading a studen
def get_student_by_id(student_id: int) -> dict | None:
    with get_connection() as conn:
        row = conn.execute(
            "SELECT * FROM students WHERE id = ?", #this is similar to f""SELECT * FROM students WHERE id = {student_id}", but that allows for input for executable code wheras i just want raw data, to avoid errord with input that has punctuation
            (student_id,) #the inner comma is to tell python i want a single value tuple  instead of a single value alone like 5
        ).fetchone()

        if row is None:
            return None

        return dict(row)


# updating a student's information
def update_student(
    student_id: int,
    full_name: str,
    grade: str,
    subject: str,
    hourly_rate: float,
    notes: str = "",
) -> dict | None:
    with get_connection() as conn:
        curser = conn.execute(
            """
            UPDATE students
            SET full_name = ?, grade = ?, subject = ?, hourly_rate = ?, notes = ?
            WHERE id = ?
            """, #without the id specification, sql will over write the entire table
            (full_name, grade, subject, hourly_rate, notes, student_id)
        )

        if curser.rowcount == 0: #this is to guard against some1 who will update a row that does not exist to prevent SQL updating the rowcount cvalue to just 0
            return None

        row = conn.execute(
            "SELECT * FROM students WHERE id = ?",
            (student_id,)
        ).fetchone()

        return dict(row)


# deleting a student
def delete_student(student_id: int) -> bool:
    with get_connection() as conn:
        curser = conn.execute(
            "DELETE FROM students WHERE id = ?",
            (student_id,)
        )

        if curser.rowcount == 0:
            return False

        return True


#creating a similar function to how we manage the student's table but this time for sessions
def create_session(
    student_id: int,
    session_date: str,
    duration_hours: float,
    topic: str,
    notes: str = "",
) -> dict:
    with get_connection() as conn: #student's session connetion to the fastAPI
        cursor = conn.execute(
            """
            INSERT INTO sessions (student_id, session_date, duration_hours, topic, notes)
            VALUES (?, ?, ?, ?, ?)
            """,
            (student_id, session_date, duration_hours, topic, notes)
        )
        new_id = cursor.lastrowid #automatically genarating the id on the last row using sqlite3 attribute
        row = conn.execute(
            "SELECT * FROM sessions WHERE id = ?",
            (new_id,)
        ).fetchone()
        return dict(row)


def get_sessions_for_student(student_id: int) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM sessions
            WHERE student_id = ?
            ORDER BY session_date DESC, id DESC
            """,
            (student_id,)
        ).fetchall()

        result = []
        for row in rows:
            result.append(dict(row))
        return result


def delete_session(session_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM sessions WHERE id = ?",
            (session_id,)
        )

        if cursor.rowcount == 0:
            return False

        return True



#ADDING METHODS FOR MARKS
def create_mark(
    student_id: int,
    assessment_name: str,
    score: float,
    max_score: float,
    assessment_date: str,
) -> dict:
    with get_connection() as conn:
        cursor = conn.execute(
            """
            INSERT INTO marks (student_id, assessment_name, score, max_score, assessment_date)
            VALUES (?, ?, ?, ?, ?)
            """,
            (student_id, assessment_name, score, max_score, assessment_date)
        )
        new_id = cursor.lastrowid
        row = conn.execute(
            "SELECT * FROM marks WHERE id = ?",
            (new_id,)
        ).fetchone()
        return dict(row)


def get_marks_for_student(student_id: int) -> list[dict]:
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT * FROM marks
            WHERE student_id = ?
            ORDER BY assessment_date ASC, id ASC
            """,
            (student_id,)
        ).fetchall()

        result = []
        for row in rows:
            result.append(dict(row))
        return result


def delete_mark(mark_id: int) -> bool:
    with get_connection() as conn:
        cursor = conn.execute(
            "DELETE FROM marks WHERE id = ?",
            (mark_id,)
        )

        if cursor.rowcount == 0:
            return False

        return True






    