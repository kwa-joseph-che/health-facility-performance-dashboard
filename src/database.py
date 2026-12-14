"""SQLite loader for dashboard data and SQL exploration."""
import sqlite3
from pathlib import Path
import pandas as pd

def build_database(csv_path="data/raw/facility_monthly.csv", db_path="data/facility_performance.sqlite"):
    """Load CSV into a SQLite table and return database path."""
    df = pd.read_csv(csv_path)
    path = Path(db_path); path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as conn:
        df.to_sql("facility_monthly", conn, if_exists="replace", index=False)
    return path
