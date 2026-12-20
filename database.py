import sqlite3
from datetime import datetime

DB_FILE = "invoices.db"


def _connect():
    conn = sqlite3.connect(DB_FILE)
    conn.execute(
        """CREATE TABLE IF NOT EXISTS approved (
               vendor_key TEXT,
               number_key TEXT,
               vendor TEXT,
               invoice_number TEXT,
               total REAL,
               approved_at TEXT,
               PRIMARY KEY (vendor_key, number_key)
           )"""
    )
    return conn


def make_key(vendor, number):
    """Same vendor + same invoice number = same invoice (ignoring case and spaces)."""
    return (str(vendor or "").strip().lower(), str(number or "").strip().lower())


def get_seen():
    """All invoices approved before, as a set of (vendor, number) keys."""
    conn = _connect()
    rows = conn.execute("SELECT vendor_key, number_key FROM approved").fetchall()
    conn.close()
    return set(rows)


def record(data):
    """Remember an approved invoice so a second copy is flagged as a duplicate."""
    vendor_key, number_key = make_key(data.get("vendor"), data.get("invoice_number"))
    if not vendor_key or not number_key:
        return False  # cannot remember an invoice with no vendor or number
    conn = _connect()
    conn.execute(
        "INSERT OR IGNORE INTO approved VALUES (?, ?, ?, ?, ?, ?)",
        (vendor_key, number_key, data.get("vendor"), data.get("invoice_number"),
         data.get("total"), datetime.now().isoformat(timespec="seconds")),
    )
    conn.commit()
    conn.close()
    return True


def count():
    conn = _connect()
    n = conn.execute("SELECT COUNT(*) FROM approved").fetchone()[0]
    conn.close()
    return n


def clear():
    conn = _connect()
    conn.execute("DELETE FROM approved")
    conn.commit()
    conn.close()
