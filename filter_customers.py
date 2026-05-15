import pandas as pd
from openpyxl.styles import PatternFill

df = pd.read_csv("customers.csv")
filtered = df[df["balance"] > 1000]

writer = pd.ExcelWriter("high_balance_customers.xlsx", engine="openpyxl")
filtered.to_excel(writer, index=False, sheet_name="High Balance")

wb = writer.book
ws = writer.sheets["High Balance"]

yellow = PatternFill("solid", fgColor="FFD700")
for cell in ws[1]:
    cell.fill = yellow

writer.close()
print("Done! Check high_balance_customers.xlsx")
