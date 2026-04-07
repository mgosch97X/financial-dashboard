import sqlite3
import pandas as pd

# Read the CSV
df = pd.read_csv("stock_data.csv")

# Connect to SQLite (creates the file if it doesn't exist)
conn = sqlite3.connect("stocks.db")
cursor = conn.cursor()

# Create the table
cursor.execute("""
    DROP TABLE IF EXISTS stock_prices;
""")

cursor.execute("""
    CREATE TABLE stock_prices (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ticker TEXT NOT NULL,
        sector TEXT NOT NULL,
        date DATE NOT NULL,
        open REAL,
        high REAL,
        low REAL,
        close REAL,
        adj_close REAL,
        volume INTEGER
    );
""")

# Insert the data
df.to_sql("stock_prices", conn, if_exists="replace", index=False)

# Verify
count = cursor.execute("SELECT COUNT(*) FROM stock_prices").fetchone()[0]
print(f"Loaded {count} rows into stocks.db")

conn.commit()
conn.close()