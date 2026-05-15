import sqlite3
import json
from flask import Flask, request, jsonify
from datetime import datetime

app = Flask(__name__)
DB = "business_books.db"

def connect():
    return sqlite3.connect(DB)

@app.route("/payment/callback", methods=["POST"])
def mpesa_callback():
    data = request.get_json()
    
    try:
        # Safaricom sends nested JSON — drill into it
        result = data["Body"]["stkCallback"]
        result_code = result["ResultCode"]
        
        if result_code != 0:
            print(f"Payment failed: {result['ResultDesc']}")
            return jsonify({"ResultCode": 0, "ResultDesc": "Accepted"})
        
        # Extract payment details from callback metadata
        items = result["CallbackMetadata"]["Item"]
        meta = {item["Name"]: item.get("Value") for item in items}
        
        amount = meta.get("Amount")
        phone = str(meta.get("PhoneNumber"))
        mpesa_ref = meta.get("MpesaReceiptNumber")
        date = datetime.now().strftime("%Y-%m-%d")
        
        print(f"\n✓ Payment received: KES {amount} from {phone} | Ref: {mpesa_ref}")
        
        # Find customer by phone number
        conn = connect()
        cursor = conn.cursor()
        cursor.execute("SELECT customer_id, name, balance, business_id FROM customers WHERE phone=?", (phone,))
        customer = cursor.fetchone()
        
        if customer:
            customer_id, name, old_balance, business_id = customer
            new_balance = old_balance - amount  # payment reduces balance
            cursor.execute(
                "UPDATE customers SET balance=?, last_transaction=? WHERE customer_id=? AND business_id=?",
                (new_balance, date, customer_id, business_id)
            )
            cursor.execute(
                "INSERT INTO transactions (customer_id, amount, type, description, date) VALUES (?,?,?,?,?)",
                (customer_id, -amount, "payment", f"M-Pesa {mpesa_ref}", date)
            )
            conn.commit()
            print(f"✓ {name}: KES {old_balance} → KES {new_balance}")
        else:
            print(f"✗ No customer found with phone {phone}")
        
        conn.close()
        
    except Exception as e:
        print(f"Callback error: {e}")
    
    # Always return 200 to Safaricom or they'll keep retrying
    return jsonify({"ResultCode": 0, "ResultDesc": "Accepted"})

@app.route("/", methods=["GET"])
def index():
    return "Business Books M-Pesa Server Running", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
