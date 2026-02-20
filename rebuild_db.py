import pandas as pd
import sqlite3

print("Loading CSV...")

# Load CSV
df = pd.read_csv("2020-Apr.csv")

print("CSV loaded.")

# Create fresh DB
conn = sqlite3.connect("ecommerce_clean.db")

print("Writing to SQLite...")

df.to_sql("events", conn, if_exists="replace", index=False)

conn.close()

print("Database rebuilt successfully.")