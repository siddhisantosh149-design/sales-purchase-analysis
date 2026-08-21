"""
explore_sql.py
Runs exploratory SQL queries against sales.db and prints the results.
"""

import sqlite3
import pandas as pd

DB_PATH = "../db/sales.db"
conn = sqlite3.connect(DB_PATH)

def run_query(title, query):
    print(f"\n{'='*60}")
    print(title)
    print('='*60)
    df = pd.read_sql_query(query, conn)
    print(df.to_string(index=False))
    return df

# ---- Query 1: Total revenue and order count ----
run_query("Overall Revenue Summary", """
    SELECT 
        COUNT(*) AS total_orders,
        ROUND(SUM(Total_Amount), 2) AS total_revenue,
        ROUND(AVG(Total_Amount), 2) AS avg_order_value
    FROM sales
    WHERE Order_Status = 'Delivered'
""")

# ---- Query 2: Revenue by order status ----
run_query("Orders and Revenue by Status", """
    SELECT 
        Order_Status,
        COUNT(*) AS num_orders,
        ROUND(SUM(Total_Amount), 2) AS revenue
    FROM sales
    GROUP BY Order_Status
    ORDER BY revenue DESC
""")

# ---- Query 3: Top 10 customers by total spend ----
run_query("Top 10 Customers by Spend", """
    SELECT 
        Customer_ID,
        COUNT(*) AS num_orders,
        ROUND(SUM(Total_Amount), 2) AS total_spent
    FROM sales
    WHERE Order_Status = 'Delivered'
    GROUP BY Customer_ID
    ORDER BY total_spent DESC
    LIMIT 10
""")

# ---- Query 4: Revenue by payment mode ----
run_query("Revenue by Payment Mode", """
    SELECT 
        Payment_Mode,
        COUNT(*) AS num_orders,
        ROUND(SUM(Total_Amount), 2) AS revenue
    FROM sales
    WHERE Order_Status = 'Delivered'
    GROUP BY Payment_Mode
    ORDER BY revenue DESC
""")

# ---- Query 5: Monthly revenue trend ----
run_query("Monthly Revenue Trend", """
    SELECT 
        strftime('%Y-%m', Order_Date) AS month,
        COUNT(*) AS num_orders,
        ROUND(SUM(Total_Amount), 2) AS revenue
    FROM sales
    WHERE Order_Status = 'Delivered'
    GROUP BY month
    ORDER BY month
""")

# ---- Query 6: Top 10 best-selling products (needs a JOIN with products) ----
run_query("Top 10 Best-Selling Products", """
    SELECT 
        p.Product_Name,
        p.Category,
        SUM(s.Quantity) AS units_sold,
        ROUND(SUM(s.Total_Amount), 2) AS revenue
    FROM sales s
    JOIN products p ON s.Product_ID = p.Product_ID
    WHERE s.Order_Status = 'Delivered'
    GROUP BY p.Product_Name, p.Category
    ORDER BY revenue DESC
    LIMIT 10
""")

conn.close()
print("\n\nAll queries completed.")
