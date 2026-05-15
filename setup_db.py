import sqlite3

# Connect to DB — creates the file if it doesn't exist
conn = sqlite3.connect("business_books.db")
cursor = conn.cursor()

# Create customers table — same structure as our CSV
cursor.execute("""
    CREATE TABLE IF NOT EXISTS customers (
        customer_id TEXT PRIMARY KEY,
        name TEXT,
        phone TEXT,
        business_type TEXT,
        balance REAL,
        last_transaction TEXT
    )
""")

# Insert the 8 customers
customers = [
    ("C001","James Mwangi","0712345678","Retail Shop",2500.00,"2024-05-01"),
    ("C002","Aisha Wanjiku","0723456789","Wholesale",800.00,"2024-05-03"),
    ("C003","Peter Otieno","0734567890","Phone Repair",1500.00,"2024-04-28"),
    ("C004","Grace Njeri","0745678901","Club",450.00,"2024-05-05"),
    ("C005","Samuel Kipchoge","0756789012","Retail Shop",3200.00,"2024-05-02"),
    ("C006","Fatuma Hassan","0767890123","Wholesale",950.00,"2024-04-30"),
    ("C007","David Mutua","0778901234","Phone Repair",1100.00,"2024-05-04"),
    ("C008","Mary Wambui","0789012345","Club",200.00,"2024-05-06"),
]

cursor.executemany("INSERT OR IGNORE INTO customers VALUES (?,?,?,?,?,?)", customers)
conn.commit()
conn.close()
print("Database ready. business_books.db created.")
