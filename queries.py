"""
queries.py
----------
Contains five analytical SQL queries executed against warehouse.db.
Results are printed as neatly formatted tables.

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
# Queries
# ---------------------------------------------------------------------------
QUERIES = [
    {
        "title": "Query 1 — Average Math Score by Parental Education",
        "sql": """
            SELECT  d.parent_education         AS "Parental Education",
                    ROUND(AVG(f.math_score), 2) AS "Avg Math Score"
            FROM    FactPerformance f
            JOIN    DimExam d ON f.exam_key = d.exam_key
            GROUP BY d.parent_education
            ORDER BY "Avg Math Score" DESC;
        """,
    },
    {
        "title": "Query 2 — Average Reading Score by Lunch Type",
        "sql": """
            SELECT  d.lunch                        AS "Lunch Type",
                    ROUND(AVG(f.reading_score), 2)  AS "Avg Reading Score"
            FROM    FactPerformance f
            JOIN    DimExam d ON f.exam_key = d.exam_key
            GROUP BY d.lunch
            ORDER BY "Avg Reading Score" DESC;
        """,
    },
    {
        "title": "Query 3 — Top 10 Universities by State (count)",
        "sql": """
            SELECT  state           AS "State",
                    COUNT(*)        AS "Number of Universities"
            FROM    DimUniversity
            WHERE   state != 'Unknown'
            GROUP BY state
            ORDER BY "Number of Universities" DESC
            LIMIT 10;
        """,
    },
    {
        "title": "Query 4 — Number of Students by Department",
        "sql": """
            SELECT  department      AS "Department",
                    COUNT(*)        AS "Student Count"
            FROM    DimStudent
            GROUP BY department
            ORDER BY "Student Count" DESC;
        """,
    },
    {
        "title": "Query 5 — Average Overall Score by Gender",
        "sql": """
            SELECT  d.gender                          AS "Gender",
                    ROUND(AVG(f.average_score), 2)     AS "Avg Overall Score"
            FROM    FactPerformance f
            JOIN    DimExam d ON f.exam_key = d.exam_key
            GROUP BY d.gender
            ORDER BY "Avg Overall Score" DESC;
        """,
    },
]

# ---------------------------------------------------------------------------
# Public API
# ---------------------------------------------------------------------------

def run_queries() -> None:
    """Execute all analytical queries and print results."""
    conn = sqlite3.connect(WAREHOUSE_PATH)

    for q in QUERIES:
        print(f"\n{'=' * 60}")
        print(f"  {q['title']}")
        print(f"{'=' * 60}")
        df = pd.read_sql_query(q["sql"], conn)
        if df.empty:
            print("  (no results)")
        else:
            print(df.to_string(index=False))
        print()

    conn.close()
