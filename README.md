# Business Books — Kenyan SME Bookkeeping System

A lightweight web-based bookkeeping system built for Kenyan small businesses — retail shops, wholesale stores, phone repair shops, clubs, and more.

## Features

- **Multi-business support** — each business has isolated customer and transaction data
- **Customer ledger** — track balances, credit, and payment history per customer
- **M-Pesa C2B integration** — real-time payment recording via Safaricom Daraja API
- **Excel reports** — export transaction and balance reports as .xlsx files
- **Auto-backup** — SQLite database backed up on every startup
- **Mobile-friendly** — browser-based UI, no app install needed

## Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python 3, Flask |
| Database | SQLite + pandas |
| Payments | Safaricom Daraja C2B API |
| Reports | openpyxl |
| Frontend | Jinja2 templates, plain CSS |
| Runtime | Termux (Android) / Linux |

## Project Structure

```
business_books/
├── app.py                  # Main Flask app
├── business_books.py       # DB models and business logic
├── mpesa_callback.py       # Daraja C2B callback handler
├── register_urls.py        # Registers callback URL with Safaricom
├── backup.py               # Auto-backup logic
├── setup_db.py             # DB initialization
├── templates/              # Jinja2 HTML templates
├── static/                 # CSS
└── requirements.txt
```

## Setup

Clone the repo and install dependencies:

    git clone https://github.com/YOUR_USERNAME/business-books.git
    cd business-books
    python -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python setup_db.py
    python app.py

Visit http://localhost:5000

## M-Pesa Integration

Uses Safaricom Daraja C2B API (sandbox and production ready).

How it works:
1. Safaricom POSTs payment data to /mpesa/callback
2. App parses receipt number, amount and phone number
3. Transaction is recorded and customer balance updated in real time

Supports callback URL registration via register_urls.py

## Author

**Thaddeus Arama** — Python Developer, Narok, Kenya

Built to solve real bookkeeping problems for Kenyan small businesses.
