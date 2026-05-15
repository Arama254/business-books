import sqlite3
import pandas as pd
from openpyxl.styles import PatternFill
from datetime import datetime
import shutil

DB = "business_books.db"

def auto_backup():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    shutil.copy(DB, f"backup_{timestamp}.db")
    print(f"✓ Auto-backup created.")

def connect():
    return sqlite3.connect(DB)

def get_float(prompt):
    while True:
        try:
            return float(input(prompt).strip())
        except ValueError:
            print("✗ Enter a number only e.g. 1800")

def get_date(prompt):
    while True:
        date = input(prompt).strip()
        try:
            datetime.strptime(date, "%Y-%m-%d")
            return date
        except ValueError:
            print("✗ Use format YYYY-MM-DD e.g. 2024-05-15")

def select_business():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, type, owner FROM businesses")
    businesses = cursor.fetchall()
    conn.close()

    if not businesses:
        print("No businesses found. Add one first.")
        return None

    print("\n--- Select Business ---")
    for b in businesses:
        print(f"{b[0]}. {b[1]} ({b[2]}) - {b[3]}")
    
    while True:
        try:
            choice = int(input("Business ID: ").strip())
            ids = [b[0] for b in businesses]
            if choice in ids:
                name = next(b[1] for b in businesses if b[0] == choice)
                print(f"✓ Working on: {name}")
                return choice
            print("✗ Invalid ID.")
        except ValueError:
            print("✗ Enter a number.")

def add_business():
    print("\n--- Add New Business ---")
    name = input("Business Name: ").strip()
    btype = input("Type (Retail/Wholesale/Club/Phone Repair): ").strip()
    owner = input("Owner Name: ").strip()
    phone = input("Owner Phone: ").strip()

    conn = connect()
    conn.execute(
        "INSERT INTO businesses (name, type, owner, phone) VALUES (?,?,?,?)",
        (name, btype, owner, phone)
    )
    conn.commit()
    conn.close()
    print(f"✓ {name} added.")

def add_customer(business_id):
    print("\n--- Add New Customer ---")
    customer_id = input("Customer ID: ").strip().upper()
    name = input("Name: ").strip()
    phone = input("Phone: ").strip()
    business_type = input("Type (Retail/Wholesale/Club/Phone Repair): ").strip()
    balance = get_float("Opening Balance (KES): ")
    date = get_date("Date (YYYY-MM-DD): ")

    conn = connect()
    try:
        conn.execute(
            "INSERT INTO customers VALUES (?,?,?,?,?,?,?)",
            (customer_id, name, phone, business_type, balance, date, business_id)
        )
        conn.execute(
            "INSERT INTO transactions (customer_id, amount, type, description, date) VALUES (?,?,?,?,?)",
            (customer_id, balance, "opening", "Opening balance", date)
        )
        conn.commit()
        print(f"✓ {name} added.")
    except sqlite3.IntegrityError:
        print(f"✗ ID {customer_id} already exists.")
    finally:
        conn.close()

def record_transaction(business_id):
    print("\n--- Record Transaction ---")
    customer_id = input("Customer ID: ").strip().upper()
    print("Types: sale, payment, credit")
    trans_type = input("Transaction type: ").strip().lower()
    amount = get_float("Amount (negative=payment): ")
    description = input("Description (optional): ").strip()
    date = get_date("Date (YYYY-MM-DD): ")

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name, balance FROM customers WHERE customer_id=? AND business_id=?",
        (customer_id, business_id)
    )
    row = cursor.fetchone()

    if not row:
        print(f"✗ Customer {customer_id} not found in this business.")
        conn.close()
        return

    name, old_balance = row
    new_balance = old_balance + amount
    cursor.execute(
        "UPDATE customers SET balance=?, last_transaction=? WHERE customer_id=? AND business_id=?",
        (new_balance, date, customer_id, business_id)
    )
    cursor.execute(
        "INSERT INTO transactions (customer_id, amount, type, description, date) VALUES (?,?,?,?,?)",
        (customer_id, amount, trans_type, description, date)
    )
    conn.commit()
    conn.close()
    print(f"✓ {name}: KES {old_balance} → KES {new_balance}")

def view_history(business_id):
    print("\n--- Transaction History ---")
    customer_id = input("Customer ID: ").strip().upper()

    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name FROM customers WHERE customer_id=? AND business_id=?",
        (customer_id, business_id)
    )
    row = cursor.fetchone()
    if not row:
        print(f"✗ Customer {customer_id} not found in this business.")
        conn.close()
        return

    df = pd.read_sql(
        "SELECT date, type, amount, description FROM transactions WHERE customer_id=? ORDER BY date",
        conn, params=(customer_id,)
    )
    conn.close()
    print(f"\nHistory for {row[0]}:")
    print(df.to_string(index=False))

def generate_report(business_id):
    print("\n--- Generate Report ---")
    threshold = get_float("Minimum balance (KES): ")

    conn = connect()
    df = pd.read_sql(
        "SELECT * FROM customers WHERE balance >= ? AND business_id=? ORDER BY balance DESC",
        conn, params=(threshold, business_id)
    )
    conn.close()

    if df.empty:
        print("No customers found.")
        return

    filename = f"report_b{business_id}_{threshold:.0f}.xlsx"
    writer = pd.ExcelWriter(filename, engine="openpyxl")
    df.to_excel(writer, index=False, sheet_name="Report")
    ws = writer.sheets["Report"]
    yellow = PatternFill("solid", fgColor="FFD700")
    for cell in ws[1]:
        cell.fill = yellow
    writer.close()
    print(f"✓ {filename} saved ({len(df)} customers)")

def view_all(business_id):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute(
        "SELECT customer_id, name, business_type, balance FROM customers WHERE business_id=? ORDER BY balance DESC",
        (business_id,)
    )
    rows = cursor.fetchall()
    conn.close()
    print(f"\n{'ID':<6} {'Name':<20} {'Type':<15} {'Balance':>10}")
    print("-" * 55)
    for row in rows:
        print(f"{row[0]:<6} {row[1]:<20} {row[2]:<15} KES {row[3]:>8.2f}")

def main():
    auto_backup()
    while True:
        print("\n=== Business Books ===")
        print("1. Select / Switch Business")
        print("2. Add New Business")
        print("3. Exit")
        choice = input("Choose (1-3): ").strip()

        if choice == "2":
            add_business()
        elif choice == "3":
            print("Goodbye.")
            break
        elif choice == "1":
            business_id = select_business()
            if not business_id:
                continue
            while True:
                print("\n=== Business Menu ===")
                print("1. Add Customer")
                print("2. Record Transaction")
                print("3. View Transaction History")
                print("4. Generate Report")
                print("5. View All Customers")
                print("6. Switch Business")
                choice2 = input("Choose (1-6): ").strip()
                if choice2 == "1": add_customer(business_id)
                elif choice2 == "2": record_transaction(business_id)
                elif choice2 == "3": view_history(business_id)
                elif choice2 == "4": generate_report(business_id)
                elif choice2 == "5": view_all(business_id)
                elif choice2 == "6": break
                else: print("Invalid choice.")
        else:
            print("Invalid choice.")

main()
