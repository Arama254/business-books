import sqlite3
import pandas as pd
from openpyxl.styles import PatternFill
from flask import Flask, render_template, request, redirect, url_for, send_file
from datetime import datetime
import shutil

app = Flask(__name__)
DB = "business_books.db"

def connect():
    return sqlite3.connect(DB)

def auto_backup():
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    shutil.copy(DB, f"backup_{timestamp}.db")

# ── ROUTES ──────────────────────────────────────────

@app.route("/")
def index():
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, type, owner FROM businesses")
    businesses = cursor.fetchall()
    conn.close()
    return render_template("index.html", businesses=businesses)

@app.route("/business/<int:bid>")
def dashboard(bid):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT name, type, owner FROM businesses WHERE id=?", (bid,))
    business = cursor.fetchone()
    cursor.execute("SELECT COUNT(*) FROM customers WHERE business_id=?", (bid,))
    total_customers = cursor.fetchone()[0]
    cursor.execute("SELECT SUM(balance) FROM customers WHERE business_id=?", (bid,))
    total_balance = cursor.fetchone()[0] or 0
    cursor.execute("""
        SELECT c.name, t.amount, t.type, t.date 
        FROM transactions t JOIN customers c ON t.customer_id = c.customer_id
        WHERE c.business_id=? ORDER BY t.date DESC LIMIT 5
    """, (bid,))
    recent = cursor.fetchall()
    conn.close()
    return render_template("dashboard.html", business=business, bid=bid,
                           total_customers=total_customers,
                           total_balance=total_balance, recent=recent)

@app.route("/business/<int:bid>/customers")
def customers(bid):
    conn = connect()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM businesses WHERE id=?", (bid,))
    business = cursor.fetchone()
    cursor.execute("SELECT customer_id, name, phone, business_type, balance, last_transaction FROM customers WHERE business_id=? ORDER BY balance DESC", (bid,))
    customers = cursor.fetchall()
    conn.close()
    return render_template("customers.html", customers=customers, bid=bid, business=business)

@app.route("/business/<int:bid>/add_customer", methods=["GET", "POST"])
def add_customer(bid):
    if request.method == "POST":
        customer_id = request.form["customer_id"].strip().upper()
        name = request.form["name"].strip()
        phone = request.form["phone"].strip()
        business_type = request.form["business_type"].strip()
        balance = float(request.form["balance"])
        date = request.form["date"].strip()
        conn = connect()
        try:
            conn.execute("INSERT INTO customers VALUES (?,?,?,?,?,?,?)",
                        (customer_id, name, phone, business_type, balance, date, bid))
            conn.execute("INSERT INTO transactions (customer_id, amount, type, description, date) VALUES (?,?,?,?,?)",
                        (customer_id, balance, "opening", "Opening balance", date))
            conn.commit()
        except sqlite3.IntegrityError:
            conn.close()
            return render_template("add_customer.html", bid=bid, error="Customer ID already exists.")
        conn.close()
        return redirect(url_for("customers", bid=bid))
    return render_template("add_customer.html", bid=bid, error=None)

@app.route("/business/<int:bid>/transaction", methods=["GET", "POST"])
def transaction(bid):
    if request.method == "POST":
        customer_id = request.form["customer_id"].strip().upper()
        trans_type = request.form["type"].strip()
        amount = float(request.form["amount"])
        description = request.form["description"].strip()
        date = request.form["date"].strip()
        conn = connect()
        cursor = conn.cursor()
        cursor.execute("SELECT name, balance FROM customers WHERE customer_id=? AND business_id=?", (customer_id, bid))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return render_template("transaction.html", bid=bid, error="Customer not found.")
        name, old_balance = row
        new_balance = old_balance + amount
        cursor.execute("UPDATE customers SET balance=?, last_transaction=? WHERE customer_id=? AND business_id=?",
                      (new_balance, date, customer_id, bid))
        cursor.execute("INSERT INTO transactions (customer_id, amount, type, description, date) VALUES (?,?,?,?,?)",
                      (customer_id, amount, trans_type, description, date))
        conn.commit()
        conn.close()
        return redirect(url_for("customers", bid=bid))
    return render_template("transaction.html", bid=bid, error=None)

@app.route("/business/<int:bid>/report")
def report(bid):
    threshold = float(request.args.get("threshold", 0))
    conn = connect()
    df = pd.read_sql("SELECT * FROM customers WHERE balance >= ? AND business_id=? ORDER BY balance DESC",
                     conn, params=(threshold, bid))
    conn.close()
    filename = f"report_b{bid}_{threshold:.0f}.xlsx"
    writer = pd.ExcelWriter(filename, engine="openpyxl")
    df.to_excel(writer, index=False, sheet_name="Report")
    ws = writer.sheets["Report"]
    yellow = PatternFill("solid", fgColor="FFD700")
    for cell in ws[1]:
        cell.fill = yellow
    writer.close()
    return send_file(filename, as_attachment=True)

@app.route("/add_business", methods=["GET", "POST"])
def add_business():
    if request.method == "POST":
        name = request.form["name"].strip()
        btype = request.form["type"].strip()
        owner = request.form["owner"].strip()
        phone = request.form["phone"].strip()
        conn = connect()
        conn.execute("INSERT INTO businesses (name, type, owner, phone) VALUES (?,?,?,?)",
                    (name, btype, owner, phone))
        conn.commit()
        conn.close()
        return redirect(url_for("index"))
    return render_template("add_business.html")

@app.route("/payment/callback", methods=["POST"])
def payment_callback():
    from flask import jsonify
    data = request.get_json()
    try:
        result = data["Body"]["stkCallback"]
        if result["ResultCode"] != 0:
            return jsonify({"ResultCode": 0, "ResultDesc": "Accepted"})
        items = result["CallbackMetadata"]["Item"]
        meta = {item["Name"]: item.get("Value") for item in items}
        amount = meta.get("Amount")
        phone = str(meta.get("PhoneNumber"))
        mpesa_ref = meta.get("MpesaReceiptNumber")
        date = datetime.now().strftime("%Y-%m-%d")
        conn = connect()
        cursor = conn.cursor()
        cursor.execute("SELECT customer_id, name, balance, business_id FROM customers WHERE phone=?", (phone,))
        customer = cursor.fetchone()
        if customer:
            customer_id, name, old_balance, business_id = customer
            new_balance = old_balance - amount
            cursor.execute("UPDATE customers SET balance=?, last_transaction=? WHERE customer_id=? AND business_id=?",
                          (new_balance, date, customer_id, business_id))
            cursor.execute("INSERT INTO transactions (customer_id, amount, type, description, date) VALUES (?,?,?,?,?)",
                          (customer_id, -amount, "payment", f"M-Pesa {mpesa_ref}", date))
            conn.commit()
        conn.close()
    except Exception as e:
        print(f"Callback error: {e}")
    return jsonify({"ResultCode": 0, "ResultDesc": "Accepted"})

if __name__ == "__main__":
    auto_backup()
    app.run(host="0.0.0.0", port=5000, debug=True)
