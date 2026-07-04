"""
warehouse.py
------------
Responsible for:
  - Creating the Star Schema in warehouse.db (DimStudent, DimUniversity,
    DimExam, FactPerformance)
  - Loading dimension tables from cleaned DataFrames
  - Building the fact table with round-robin surrogate key mapping


NOTE — The three data sources (fake students, university API, Kaggle exams)
are **not** naturally related at the row level.  To demonstrate warehouse
integration for the assignment, each exam row is assigned a student_key and
a university_key by cycling (round-robin) through the available dimension
keys.  This is clearly an artificial linkage used solely for academic
demonstration purposes.
"""

import os
import sqlite3

import pandas as pd

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
WAREHOUSE_PATH = os.path.join(DATA_DIR, "warehouse.db")

# ---------------------------------------------------------------------------
# Schema DDL
# ---------------------------------------------------------------------------
_DDL = """
-- Dimension: Students
CREATE TABLE IF NOT EXISTS DimStudent (
    student_key   INTEGER PRIMARY KEY,
    student_name  TEXT,
    department    TEXT,
    course        TEXT,
    city          TEXT
);

-- Dimension: Universities
CREATE TABLE IF NOT EXISTS DimUniversity (
    university_key  INTEGER PRIMARY KEY,
    name            TEXT,
    state           TEXT,
    country         TEXT,
    domain          TEXT,
    website         TEXT
);

-- Dimension: Exam profiles
CREATE TABLE IF NOT EXISTS DimExam (
    exam_key          INTEGER PRIMARY KEY,
    gender            TEXT,
    race              TEXT,
    parent_education  TEXT,
    lunch             TEXT,
    prep_course       TEXT
);

-- Fact table
CREATE TABLE IF NOT EXISTS FactPerformance (
    performance_key  INTEGER PRIMARY KEY AUTOINCREMENT,
    student_key      INTEGER,
    university_key   INTEGER,
    exam_key         INTEGER,
    math_score       REAL,
    reading_score    REAL,
    writing_score    REAL,
    average_score    REAL,
    FOREIGN KEY (student_key)     REFERENCES DimStudent(student_key),
    FOREIGN KEY (university_key)  REFERENCES DimUniversity(university_key),
    FOREIGN KEY (exam_key)        REFERENCES DimExam(exam_key)
);
"""

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def build_warehouse(
    students_df: pd.DataFrame,
    universities_df: pd.DataFrame,
    exams_df: pd.DataFrame,
) -> str:
    """
    Create warehouse.db, load dimensions, and populate the fact table.

    Parameters
    ----------
    students_df, universities_df, exams_df
        Cleaned DataFrames produced by etl.transform().

    Returns
    -------
    str
        Absolute path to the warehouse database.
    """
    os.makedirs(DATA_DIR, exist_ok=True)

    # Start fresh every run
    if os.path.exists(WAREHOUSE_PATH):
        os.remove(WAREHOUSE_PATH)

    conn = sqlite3.connect(WAREHOUSE_PATH)
    cursor = conn.cursor()

    # ---- Create schema ----
    cursor.executescript(_DDL)
    conn.commit()
    print("  Warehouse schema created (Star Schema)")

    # ---- Load DimStudent ----
    dim_student = students_df.rename(columns={"student_id": "student_key"})[
        ["student_key", "student_name", "department", "course", "city"]
    ]
    dim_student.to_sql("DimStudent", conn, if_exists="replace", index=False)
    print(f"  DimStudent loaded -> {len(dim_student)} rows")

    # ---- Load DimUniversity ----
    dim_uni = universities_df[
        ["university_key", "name", "state", "country", "domain", "website"]
    ]
    dim_uni.to_sql("DimUniversity", conn, if_exists="replace", index=False)
    print(f"  DimUniversity loaded -> {len(dim_uni)} rows")

    # ---- Load DimExam ----
    dim_exam = exams_df[
        ["exam_key", "gender", "race", "parent_education", "lunch", "prep_course"]
    ]
    dim_exam.to_sql("DimExam", conn, if_exists="replace", index=False)
    print(f"  DimExam loaded -> {len(dim_exam)} rows")

    # ---- Build FactPerformance (round-robin mapping) ----
    student_keys = dim_student["student_key"].tolist()
    uni_keys = dim_uni["university_key"].tolist()

    fact_rows = []
    for idx, row in exams_df.iterrows():
        sk = student_keys[idx % len(student_keys)]
        uk = uni_keys[idx % len(uni_keys)]
        math  = row.get("math_score", 0)
        read  = row.get("reading_score", 0)
        write = row.get("writing_score", 0)
        avg   = round((math + read + write) / 3, 2)

        fact_rows.append({
            "student_key":    sk,
            "university_key": uk,
            "exam_key":       row["exam_key"],
            "math_score":     math,
            "reading_score":  read,
            "writing_score":  write,
            "average_score":  avg,
        })

    fact_df = pd.DataFrame(fact_rows)
    fact_df.to_sql("FactPerformance", conn, if_exists="replace", index=False)
    print(f"  FactPerformance loaded -> {len(fact_df)} rows")
    print(f"     (Round-robin mapping used — see module docstring for rationale)")

    conn.close()
    return WAREHOUSE_PATH
