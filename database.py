"""
database.py
-----------
Responsible for:
  - Creating the SQLite student database (student.db)
  - Creating the Students table
  - Generating ~25 fake student records using Faker

"""

import os
import sqlite3
from faker import Faker

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DB_PATH = os.path.join(DATA_DIR, "student.db")

DEPARTMENTS = ["Computer Science", "Mathematics", "Physics", "Chemistry", "Biology"]
COURSES = [
    "Data Engineering", "Machine Learning", "Statistics",
    "Organic Chemistry", "Quantum Physics", "Genetics",
    "Algorithms", "Linear Algebra", "Thermodynamics",
]

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def create_database(num_students: int = 25) -> str:
    """
    Create student.db with a Students table and insert fake records.

    Returns
    -------
    str
        Absolute path to the created database file.
    """
    os.makedirs(DATA_DIR, exist_ok=True)

    # Remove stale DB so every run is fresh
    if os.path.exists(DB_PATH):
        os.remove(DB_PATH)

    fake = Faker("en_IN")  # Indian locale for realistic Indian city names
    Faker.seed(42)          # Reproducible results

    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # ---- Create table ----
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS Students (
            student_id   INTEGER PRIMARY KEY AUTOINCREMENT,
            student_name TEXT    NOT NULL,
            course       TEXT    NOT NULL,
            department   TEXT    NOT NULL,
            city         TEXT    NOT NULL
        );
    """)

    # ---- Insert fake records ----
    rows = []
    for _ in range(num_students):
        rows.append((
            fake.name(),
            fake.random_element(COURSES),
            fake.random_element(DEPARTMENTS),
            fake.city(),
        ))

    cursor.executemany(
        "INSERT INTO Students (student_name, course, department, city) VALUES (?, ?, ?, ?)",
        rows,
    )

    conn.commit()

    # ---- Quick verification ----
    cursor.execute("SELECT COUNT(*) FROM Students")
    count = cursor.fetchone()[0]
    print(f"  Inserted {count} student records into {DB_PATH}")

    cursor.execute("SELECT * FROM Students LIMIT 5")
    sample = cursor.fetchall()
    print("  Sample rows:")
    for r in sample:
        print(f"     {r}")

    conn.close()
    return DB_PATH
