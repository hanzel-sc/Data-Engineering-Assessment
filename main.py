"""
main.py — Education Data Warehouse ETL Pipeline
================================================
Run the entire pipeline with a single command:

    python main.py

Stages
------
1. Generate SQLite student database (Faker)
2. Extract data from three sources (DB, API, Kaggle)
3. Transform / clean all DataFrames
4. Build Star Schema warehouse and load data
5. Execute analytical queries and print results
"""

from database  import create_database
from etl       import (extract_students_db,
                       extract_universities_api,
                       extract_kaggle_dataset,
                       transform)
from warehouse import build_warehouse
from queries   import run_queries


def main() -> None:
    # ------------------------------------------------------------------
    # STAGE 1 — Source Database Creation
    # ------------------------------------------------------------------
    print("=" * 60)
    print("  STAGE 1 · Creating Student Database (Faker)")
    print("=" * 60)
    db_path = create_database()
    print(f"  Database saved to: {db_path}\n")

    # ------------------------------------------------------------------
    # STAGE 2 — Extraction
    # ------------------------------------------------------------------
    print("=" * 60)
    print("  STAGE 2 · Extracting Data Sources")
    print("=" * 60)

    print("\n  [Source 1] SQLite student.db")
    students_df = extract_students_db()

    print("\n  [Source 2] Universities API (HiPolabs)")
    universities_df = extract_universities_api()

    print("\n  [Source 3] Kaggle — Students Performance in Exams")
    exams_df = extract_kaggle_dataset()

    # ------------------------------------------------------------------
    # STAGE 3 — Transformation
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("  STAGE 3 · Transforming & Cleaning Data")
    print("=" * 60)
    students_df, universities_df, exams_df = transform(
        students_df, universities_df, exams_df
    )

    # ------------------------------------------------------------------
    # STAGE 4 — Warehouse Loading
    # ------------------------------------------------------------------
    print("\n" + "=" * 60)
    print("  STAGE 4 · Building Data Warehouse (Star Schema)")
    print("=" * 60)
    wh_path = build_warehouse(students_df, universities_df, exams_df)
    print(f"  Warehouse saved to: {wh_path}\n")

    # ------------------------------------------------------------------
    # STAGE 5 — Analytical Queries
    # ------------------------------------------------------------------
    print("=" * 60)
    print("  STAGE 5 · Running Analytical Queries")
    print("=" * 60)
    run_queries()

    print("=" * 60)
    print("  Pipeline complete!  All stages finished successfully.")
    print("=" * 60)


if __name__ == "__main__":
    main()
