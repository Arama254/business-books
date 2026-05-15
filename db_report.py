import sqlite3
import pandas as pd
from openpyxl.styles import PatternFill

# Connect to the database
conn = sqlite3.connect("business_books.db")

# pd.read_sql() runs a SQL query and returns result as a DataFrame
# This is where your SQL knowledge plugs directly into pandas
df = pd.read_sql("SELECT * FROM customers WHERE balance > 1000", conn)

conn.close()  # always close after reading

# Same Excel export pipeline as before
writer = pd.ExcelWriter("db_high_balance.xlsx", engine="openpyxl")
df.to_excel(writer, index=False, sheet_name="High Balance")

ws = writer.sheets["High Balance"]
yellow = PatternFill("solid", fgColor="FFD700")
for cell in ws[1]:
    cell.fill = yellow

writer.close()
print(f"Report done. {len(df)} customers with balance > 1000")
