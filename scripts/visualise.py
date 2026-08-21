"""
visualize.py
Generates charts from the sales database and RFM analysis, saved to output/.
"""

import sqlite3
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_style("whitegrid")
DB_PATH = "../db/sales.db"
OUTPUT_DIR = "../output"

conn = sqlite3.connect(DB_PATH)

# ============================================================
# Chart 1: Monthly Revenue Trend (line chart)
# ============================================================
print("Building Chart 1: Monthly Revenue Trend...")
monthly = pd.read_sql_query("""
    SELECT strftime('%Y-%m', Order_Date) AS month, SUM(Total_Amount) AS revenue
    FROM sales
    WHERE Order_Status = 'Delivered'
    GROUP BY month
    ORDER BY month
""", conn)

plt.figure(figsize=(10, 5))
plt.plot(monthly["month"], monthly["revenue"] / 1e6, marker="o", linewidth=2, color="#2563eb")
plt.title("Monthly Revenue Trend", fontsize=14, fontweight="bold")
plt.xlabel("Month")
plt.ylabel("Revenue (₹ Millions)")
plt.xticks(rotation=45)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/01_monthly_revenue.png", dpi=150)
plt.close()

# ============================================================
# Chart 2: Top 10 Products by Revenue (horizontal bar chart)
# ============================================================
print("Building Chart 2: Top 10 Products...")
top_products = pd.read_sql_query("""
    SELECT p.Product_Name, SUM(s.Total_Amount) AS revenue
    FROM sales s
    JOIN products p ON s.Product_ID = p.Product_ID
    WHERE s.Order_Status = 'Delivered'
    GROUP BY p.Product_Name
    ORDER BY revenue DESC
    LIMIT 10
""", conn)

plt.figure(figsize=(10, 6))
plt.barh(top_products["Product_Name"], top_products["revenue"] / 1e6, color="#059669")
plt.title("Top 10 Products by Revenue", fontsize=14, fontweight="bold")
plt.xlabel("Revenue (₹ Millions)")
plt.gca().invert_yaxis()
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/02_top_products.png", dpi=150)
plt.close()

# ============================================================
# Chart 3: Order Status Breakdown (pie chart)
# ============================================================
print("Building Chart 3: Order Status Breakdown...")
status = pd.read_sql_query("""
    SELECT Order_Status, COUNT(*) AS num_orders
    FROM sales
    GROUP BY Order_Status
""", conn)

plt.figure(figsize=(7, 7))
plt.pie(status["num_orders"], labels=status["Order_Status"], autopct="%1.1f%%",
        colors=sns.color_palette("Set2"), startangle=90)
plt.title("Order Status Breakdown", fontsize=14, fontweight="bold")
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/03_order_status.png", dpi=150)
plt.close()

conn.close()

# ============================================================
# Chart 4: Customer Segments from RFM (bar chart)
# ============================================================
print("Building Chart 4: Customer Segments (RFM)...")
rfm = pd.read_csv(f"{OUTPUT_DIR}/rfm_segments.csv")

segment_summary = rfm.groupby("Segment")["Monetary"].sum().sort_values(ascending=False) / 1e6

plt.figure(figsize=(9, 5))
segment_summary.plot(kind="bar", color="#7c3aed")
plt.title("Total Revenue by Customer Segment (RFM)", fontsize=14, fontweight="bold")
plt.xlabel("Segment")
plt.ylabel("Revenue (₹ Millions)")
plt.xticks(rotation=0)
plt.tight_layout()
plt.savefig(f"{OUTPUT_DIR}/04_rfm_segments.png", dpi=150)
plt.close()

print("\nAll 4 charts saved to the output/ folder:")
print(" - 01_monthly_revenue.png")
print(" - 02_top_products.png")
print(" - 03_order_status.png")
print(" - 04_rfm_segments.png")
