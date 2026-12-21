
import os
import sqlite3
from datetime import datetime

from checks import invoice_key


DB_FILE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "invoices.db"
)


def _connect():
    conn = sqlite3.connect(DB_FILE)

    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS approved (
            vendor_key TEXT,
            number_key TEXT,
            vendor TEXT,
            invoice_number TEXT,
            total REAL,
            approved_at TEXT,
            file_hash TEXT,
            PRIMARY KEY (vendor_key, number_key)
        )
        """
    )

    # Support older databases.
    columns = {
        row[1]
        for row in conn.execute(
            "PRAGMA table_info(approved)"
        ).fetchall()
    }

    if "file_hash" not in columns:
        conn.execute(
            "ALTER TABLE approved ADD COLUMN file_hash TEXT"
        )

    return conn


def make_key(vendor, number):
    return invoice_key(vendor, number)


def get_seen():
    """Return vendor and invoice numbers from approved invoices."""

    conn = _connect()

    try:
        rows = conn.execute(
            "SELECT vendor, invoice_number FROM approved"
        ).fetchall()

        return {
            make_key(vendor, number)
            for vendor, number in rows
        }
    finally:
        conn.close()


def get_seen_hashes():
    """Return file hashes of approved invoices."""

    conn = _connect()

    try:
        rows = conn.execute(
            """
            SELECT file_hash
            FROM approved
            WHERE file_hash IS NOT NULL
            """
        ).fetchall()

        return {row[0] for row in rows}
    finally:
        conn.close()


def get_approved():
    """Return all approved invoices for the sidebar."""

    conn = _connect()

    try:
        conn.row_factory = sqlite3.Row

        rows = conn.execute(
            """
            SELECT
                vendor,
                invoice_number,
                total,
                approved_at,
                file_hash,
                vendor_key,
                number_key
            FROM approved
            ORDER BY approved_at DESC
            """
        ).fetchall()

        return [dict(row) for row in rows]
    finally:
        conn.close()


def record(data, file_hash=None):
    """Save an invoice only after the clerk approves it."""

    vendor = data.get("vendor")
    number = data.get("invoice_number")

    vendor_key, number_key = make_key(vendor, number)

    if not vendor_key or not number_key:
        return False

    conn = _connect()

    try:
        cursor = conn.execute(
            """
            INSERT OR IGNORE INTO approved
            (
                vendor_key,
                number_key,
                vendor,
                invoice_number,
                total,
                approved_at,
                file_hash
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                vendor_key,
                number_key,
                vendor,
                number,
                data.get("total"),
                datetime.now().isoformat(timespec="seconds"),
                file_hash,
            ),
        )

        conn.commit()

        return cursor.rowcount == 1
    finally:
        conn.close()


def undo_approval(data, file_hash=None):
    """Remove one specific approved invoice."""

    vendor = data.get("vendor")
    number = data.get("invoice_number")

    vendor_key, number_key = make_key(vendor, number)

    if not vendor_key or not number_key:
        return False

    conn = _connect()

    try:
        cursor = conn.execute(
            """
            DELETE FROM approved
            WHERE vendor_key = ?
            AND number_key = ?
            AND file_hash IS ?
            """,
            (
                vendor_key,
                number_key,
                file_hash,
            ),
        )

        conn.commit()

        return cursor.rowcount == 1
    finally:
        conn.close()


def count():
    conn = _connect()

    try:
        return conn.execute(
            "SELECT COUNT(*) FROM approved"
        ).fetchone()[0]
    finally:
        conn.close()


def clear():
    """Clear all approved records. Use only for testing."""

    conn = _connect()

    try:
        conn.execute("DELETE FROM approved")
        conn.commit()
    finally:
        conn.close()
