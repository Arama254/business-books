import sqlite3

conn = sqlite3.connect("business_books.db")
cursor = conn.cursor()

# New businesses table
cursor.execute("""
    CREATE TABLE IF NOT EXISTS businesses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        type TEXT NOT NULL,
        owner TEXT,
        phone TEXT
    )
""")

# Add business_id column to customers
try:
    cursor.execute("ALTER TABLE customers ADD COLUMN business_id INTEGER DEFAULT 1")
    print("✓ business_id column added to customers.")
except Exception as e:
    print(f"Column may already exist: {e}")

# Insert a default business for existing customers
cursor.execute("""
    INSERT INTO businesses (name, type, owner, phone)
    VALUES ('Default Business', 'General', 'Owner', '0700000000')
""")

conn.commit()
conn.close()
print("✓ Businesses table created.")
