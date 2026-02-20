import duckdb

print("Creating DuckDB database...")

con = duckdb.connect("ecommerce.duckdb")

print("Loading CSV into DuckDB...")

con.execute("""
CREATE TABLE events AS
SELECT *
FROM read_csv_auto('2020-Apr.csv');
""")

print("Table created successfully.")

con.close()