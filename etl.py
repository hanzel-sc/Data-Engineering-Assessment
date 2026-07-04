"""
etl.py
------
Responsible for:
  - Extracting data from all three sources
  - Cleaning / transforming DataFrames
  - Returning clean, warehouse-ready DataFrames

"""

import os
import re
import sqlite3

import pandas as pd
import requests

# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
DATA_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
DB_PATH = os.path.join(DATA_DIR, "student.db")

UNIVERSITIES_API = "http://universities.hipolabs.com/search?country=India"

KAGGLE_DATASET = "spscientist/students-performance-in-exams"

# ---------------------------------------------------------------------------
# Helper: snake_case converter
# ---------------------------------------------------------------------------

def _to_snake_case(name: str) -> str:
    """Convert an arbitrary column name to clean snake_case."""
    name = name.strip().lower()
    name = re.sub(r"[/\-]+", "_", name)   # replace / and - with _
    name = re.sub(r"\s+", "_", name)       # replace spaces with _
    name = re.sub(r"_+", "_", name)        # collapse multiple underscores
    name = name.strip("_")
    return name


# ===================================================================
# EXTRACT
# ===================================================================

def extract_students_db() -> pd.DataFrame:
    """Read the Students table from student.db into a DataFrame."""
    conn = sqlite3.connect(DB_PATH)
    df = pd.read_sql_query("SELECT * FROM Students", conn)
    conn.close()
    print(f"  Extracted {len(df)} rows from student.db")
    return df


def extract_universities_api() -> pd.DataFrame:
    """
    Download university data from the public HiPolabs API.
    """
    print("  Calling Universities API ...")
    try:
        resp = requests.get(UNIVERSITIES_API, timeout=30)
        resp.raise_for_status()
    except requests.RequestException as exc:
        raise SystemExit(f"  API request failed: {exc}")

    data = resp.json()
    df = pd.json_normalize(data)

    # Keep only the columns we need
    keep = ["name", "state-province", "country", "domains", "web_pages"]
    df = df[[c for c in keep if c in df.columns]].copy()

    # Flatten list columns → take the first element
    for col in ("domains", "web_pages"):
        if col in df.columns:
            df[col] = df[col].apply(lambda x: x[0] if isinstance(x, list) and x else None)

    print(f"  Downloaded {len(df)} universities from API")
    return df


def extract_kaggle_dataset() -> pd.DataFrame:
    """
    Download the Kaggle exam-scores dataset via kagglehub.
    """
    print("  Downloading Kaggle dataset ...")
    try:
        import kagglehub
        path = kagglehub.dataset_download(KAGGLE_DATASET)
    except Exception as exc:
        raise SystemExit(f"  Kaggle download failed: {exc}")

    # kagglehub returns a directory; find the CSV inside it
    csv_file = None
    for root, _, files in os.walk(path):
        for f in files:
            if f.endswith(".csv"):
                csv_file = os.path.join(root, f)
                break
        if csv_file:
            break

    if csv_file is None:
        raise SystemExit("  No CSV file found in the downloaded Kaggle dataset.")

    df = pd.read_csv(csv_file)
    print(f"  Loaded {len(df)} rows from Kaggle dataset ({os.path.basename(csv_file)})")
    return df


# ===================================================================
# TRANSFORM
# ===================================================================

def transform(
    students_df: pd.DataFrame,
    universities_df: pd.DataFrame,
    exams_df: pd.DataFrame,
):
    """
    Clean and standardise all three DataFrames.

    Returns
    -------
    tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]
        (students_clean, universities_clean, exams_clean)
    """
    print("\n Transforming data ...")

    # ---- Students ----
    students_df.columns = [_to_snake_case(c) for c in students_df.columns]
    students_df.drop_duplicates(inplace=True)
    students_df.fillna("Unknown", inplace=True)
    students_df["city"] = students_df["city"].str.title()
    print(f"  Students cleaned -> {len(students_df)} rows")

    # ---- Universities ----
    universities_df.columns = [_to_snake_case(c) for c in universities_df.columns]
    universities_df.rename(columns={
        "state_province": "state",
        "domains": "domain",
        "web_pages": "website",
    }, inplace=True)
    universities_df.drop_duplicates(subset=["name"], inplace=True)
    universities_df.fillna("Unknown", inplace=True)
    universities_df["state"] = universities_df["state"].str.title()
    universities_df["country"] = universities_df["country"].str.title()
    # Add a surrogate key
    universities_df.insert(0, "university_key", range(1, len(universities_df) + 1))
    print(f"  Universities cleaned -> {len(universities_df)} rows")

    # ---- Exams ----
    exams_df.columns = [_to_snake_case(c) for c in exams_df.columns]
    exams_df.rename(columns={
        "race_ethnicity": "race",
        "parental_level_of_education": "parent_education",
        "test_preparation_course": "prep_course",
    }, inplace=True)
    exams_df.drop_duplicates(inplace=True)
    exams_df.fillna("Unknown", inplace=True)
    # Add a surrogate key
    exams_df.insert(0, "exam_key", range(1, len(exams_df) + 1))
    print(f"  Exams cleaned -> {len(exams_df)} rows")

    return students_df, universities_df, exams_df
