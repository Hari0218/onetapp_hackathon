"""
database.py
-----------
Loads the CSV dataset into a local SQLite database.
Run this once before starting the app, or call init_db() from app.py.
"""

import sqlite3
import pandas as pd
import os


DB_PATH = "sales_data.db"
CSV_PATH = os.path.join("data", "sales.csv")


def init_db():
    """Load the CSV into SQLite. Overwrites existing data on each call."""
    df = pd.read_csv(CSV_PATH)

    # Basic cleanup
    df["date"] = pd.to_datetime(df["date"])
    df["promotion_flag"] = df["promotion_flag"].astype(int)

    conn = sqlite3.connect(DB_PATH)
    # replace existing table every time so we always have fresh data
    df.to_sql("sales_data", conn, if_exists="replace", index=False)
    conn.close()
    print(f"Database initialised. {len(df)} rows loaded into '{DB_PATH}'.")


def get_connection():
    """Return a live SQLite connection. Caller is responsible for closing."""
    return sqlite3.connect(DB_PATH)


def run_query(sql: str):
    """
    Execute a SQL query and return results as a pandas DataFrame.
    Raises an exception on error — caller should handle it.
    """
    conn = get_connection()
    try:
        df = pd.read_sql_query(sql, conn)
        return df
    finally:
        conn.close()


def get_schema_info():
    """Return a plain text description of the table schema for use in prompts."""
    schema = """
Table: sales_data
Columns:
  - date        (TEXT/DATE) : format YYYY-MM-DD, e.g. '2024-01-01'
  - region      (TEXT)      : one of 'North', 'South', 'East', 'West'
  - product     (TEXT)      : e.g. 'Mango Drink', 'Energy Drink', 'Sparkling Water', 'Fruit Juice', 'Cola Classic'
  - category    (TEXT)      : one of 'Juice', 'Energy', 'Water', 'Carbonated'
  - sales       (INTEGER)   : units sold in that week for the region/product
  - inventory   (INTEGER)   : stock level at end of the period
  - promotion_flag (INTEGER): 1 = promotion was active, 0 = no promotion

Sample rows:
  date='2024-01-01', region='South', product='Mango Drink', category='Juice', sales=4200, inventory=850, promotion_flag=1
  date='2024-01-15', region='North', product='Energy Drink', category='Energy', sales=2900, inventory=700, promotion_flag=0
"""
    return schema.strip()


if __name__ == "__main__":
    init_db()
