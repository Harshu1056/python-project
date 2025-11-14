# db_loader.py
import os
import sqlite3
import pandas as pd

DB_PATH = os.path.join("database", "student_results.db")

# Expected canonical column names we'll use in the app:
CANONICAL_COLS = {
    # possible variants -> canonical name
    "department": "Department",
    "dept": "Department",
    "year": "Year",
    "semester": "Semester",
    "student_name": "Student_Name",
    "studentname": "Student_Name",
    "university_seat_number": "University_Seat_Number",
    "university seat number": "University_Seat_Number",
    "universityseatnumber": "University_Seat_Number",
    "grand_total_marks": "Grand_Total_Marks",
    "grand total marks": "Grand_Total_Marks",
    "grandtotalmarks": "Grand_Total_Marks",
    "total_marks": "Grand_Total_Marks",
    "total marks": "Grand_Total_Marks"
}

_cached_df = None

def _normalize_columns(df: pd.DataFrame) -> pd.DataFrame:
    new_cols = {}
    for col in df.columns:
        key = col.strip().lower().replace(" ", "_")
        # try variants:
        if key in CANONICAL_COLS:
            new_cols[col] = CANONICAL_COLS[key]
        else:
            # also try removing underscores
            key2 = key.replace("_", "")
            if key2 in CANONICAL_COLS:
                new_cols[col] = CANONICAL_COLS[key2]
            else:
                # default: keep original but with safe name (replace spaces with underscores)
                new_cols[col] = col.strip().replace(" ", "_")
    df = df.rename(columns=new_cols)
    return df

def load_data(force_reload: bool = False) -> pd.DataFrame:
    """
    Load the results table from the SQLite DB into a pandas DataFrame and cache it.
    If force_reload=True, reload from DB even if cached.
    """
    global _cached_df
    if _cached_df is not None and not force_reload:
        return _cached_df

    if not os.path.exists(DB_PATH):
        raise FileNotFoundError(f"Database not found at {DB_PATH}")

    conn = sqlite3.connect(DB_PATH)
    try:
        # Attempt to read the main results table. We'll try common table names.
        possible_tables = ["results", "result", "student_results", "result_sheet"]
        table = None
        for t in possible_tables:
            query = f"SELECT name FROM sqlite_master WHERE type='table' AND name='{t}'"
            cursor = conn.execute(query).fetchone()
            if cursor:
                table = t
                break

        # If none of the above matched, pick the first user table
        if table is None:
            rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()
            if not rows:
                raise RuntimeError("No tables found in the database.")
            table = rows[0][0]

        df = pd.read_sql_query(f"SELECT * FROM {table}", conn)
        df = _normalize_columns(df)

        # Ensure the canonical columns exist (add with N/A if missing)
        for required in ["Department", "Year", "Semester", "Student_Name", "University_Seat_Number", "Grand_Total_Marks"]:
            if required not in df.columns:
                df[required] = pd.NA

        # Normalize types: Year as string, Grand_Total_Marks numeric
        df["Year"] = df["Year"].astype(str).fillna("Unknown")
        df["Semester"] = df["Semester"].astype(str).fillna("Unknown")
        df["Department"] = df["Department"].astype(str).fillna("Unknown")
        # try to coerce marks to numeric (errors -> NaN -> fill 0)
        df["Grand_Total_Marks"] = pd.to_numeric(df["Grand_Total_Marks"], errors="coerce").fillna(0).astype(int)

        _cached_df = df
        return _cached_df
    finally:
        conn.close()
