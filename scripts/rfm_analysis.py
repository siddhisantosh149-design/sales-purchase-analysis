"""
rfm_analysis.py
Performs RFM (Recency, Frequency, Monetary) segmentation on customers,
using pandas, pulling data from the SQLite database.
"""

from pathlib import Path
import sqlite3
import pandas as pd

BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "db" / "sales.db"
OUTPUT_PATH = BASE_DIR / "output" / "rfm_segments.csv"

# Ensure output directory exists
OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)

conn = sqlite3.connect(DB_PATH)

# ---- Step 1: Pull delivered orders into a DataFrame ----
print("Loading delivered orders...")
query = """
    SELECT Customer_ID, Order_Date, Total_Amount
    FROM sales
    WHERE Order_Status = 'Delivered'
"""
df = pd.read_sql_query(query, conn)
conn.close()

# Convert Order_Date from text to an actual datetime type
df["Order_Date"] = pd.to_datetime(df["Order_Date"])

print(f"Loaded {len(df)} delivered orders for {df['Customer_ID'].nunique()} customers")

# ---- Step 2: Set a reference date (day after the most recent order) ----
snapshot_date = df["Order_Date"].max() + pd.Timedelta(days=1)
print(f"Snapshot date for Recency calculation: {snapshot_date.date()}")

# ---- Step 3: Calculate R, F, M per customer ----
rfm = df.groupby("Customer_ID").agg(
    Recency=("Order_Date", lambda x: (snapshot_date - x.max()).days),
    Frequency=("Order_Date", "count"),
    Monetary=("Total_Amount", "sum"),
).reset_index()

print("\nSample of raw RFM values:")
print(rfm.head(10).to_string(index=False))

# ---- Step 4: Score each metric 1-4 using quartiles ----
# Recency: lower is better (recent = good), so we reverse the labels
rfm["R_Score"] = pd.qcut(rfm["Recency"], 4, labels=[4, 3, 2, 1]).astype(int)
rfm["F_Score"] = pd.qcut(rfm["Frequency"].rank(method="first"), 4, labels=[1, 2, 3, 4]).astype(int)
rfm["M_Score"] = pd.qcut(rfm["Monetary"], 4, labels=[1, 2, 3, 4]).astype(int)

rfm["RFM_Score"] = rfm["R_Score"] + rfm["F_Score"] + rfm["M_Score"]

# ---- Step 5: Assign a segment label based on the combined score ----
def segment(score):
    if score >= 10:
        return "Champions"
    elif score >= 8:
        return "Loyal Customers"
    elif score >= 6:
        return "Potential Loyalists"
    elif score >= 4:
        return "At Risk"
    else:
        return "Lost"


rfm["Segment"] = rfm["RFM_Score"].apply(segment)

# ---- Step 6: Summarize segment sizes and value ----
print("\n" + "=" * 60)
print("Customer Segments (RFM)")
print("=" * 60)
summary = (
    rfm.groupby("Segment")
    .agg(
        num_customers=("Customer_ID", "count"),
        avg_monetary=("Monetary", "mean"),
        total_monetary=("Monetary", "sum"),
    )
    .round(2)
    .sort_values("total_monetary", ascending=False)
)
print(summary.to_string())

# ---- Step 7: Save full RFM table to CSV for later use / charts ----
rfm.to_csv(OUTPUT_PATH, index=False)
print(f"\nFull RFM table saved to {OUTPUT_PATH}")
