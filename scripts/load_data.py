"""
load_data.py
Loads customers.csv, products.csv, and sales.csv into a SQLite database.
"""

import pandas as pd
import sqlite3
import os

# ---- Paths ----
DATA_DIR = "../data"
DB_PATH = "../db/sales.db"

# ---- Step 1: Read the CSVs into pandas DataFrames ----
print("Reading CSV files...")
customers = pd.read_csv(os.path.join(DATA_DIR, "customers.csv"))
products = pd.read_csv(os.path.join(DATA_DIR, "products.csv"))
sales = pd.read_csv(os.path.join(DATA_DIR, "sales.csv"))

print(f"Customers: {customers.shape[0]} rows, {customers.shape[1]} columns")
print(f"Products:  {products.shape[0]} rows, {products.shape[1]} columns")
print(f"Sales:     {sales.shape[0]} rows, {sales.shape[1]} columns")

# ---- Step 2: Connect to (or create) the SQLite database ----
print("\nConnecting to SQLite database...")
conn = sqlite3.connect(DB_PATH)

# ---- Step 3: Write each DataFrame to a table ----
print("Writing tables...")
customers.to_sql("customers", conn, if_exists="replace", index=False)
products.to_sql("products", conn, if_exists="replace", index=False)
sales.to_sql("sales", conn, if_exists="replace", index=False)

# ---- Step 4: Quick sanity check ----
print("\nVerifying tables in the database:")
cursor = conn.cursor()
cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
for row in cursor.fetchall():
    print(" -", row[0])

conn.close()
print("\nDone! Database created at", DB_PATH)
