import sqlite3
from contextlib import contextmanager
from typing import List, Dict, Optional

from config.config import DB_PATH


@contextmanager
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    try:
        yield conn
    finally:
        conn.close()


def init_db():
    """
    Create tables if not exist.
    """
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS customers (
                customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT NOT NULL,
                phone TEXT NOT NULL
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_id INTEGER NOT NULL,
                booking_type TEXT NOT NULL,
                date TEXT NOT NULL,
                time TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'confirmed',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
            )
            """
        )

        cur.execute(
            """
            CREATE TABLE IF NOT EXISTS conversations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT NOT NULL,
                bot_response TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )

        conn.commit()


def get_or_create_customer(name: str, email: str, phone: str) -> int:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute("SELECT customer_id FROM customers WHERE email = ?", (email,))
        row = cur.fetchone()
        if row:
            return row[0]
        cur.execute(
            "INSERT INTO customers (name, email, phone) VALUES (?,?,?)",
            (name, email, phone),
        )
        conn.commit()
        return cur.lastrowid


def create_booking(customer_id: int, booking_type: str, date: str, time: str) -> int:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            INSERT INTO bookings (customer_id, booking_type, date, time)
            VALUES (?,?,?,?)
            """,
            (customer_id, booking_type, date, time),
        )
        conn.commit()
        return cur.lastrowid


def save_conversation(user: str, bot: str):
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO conversations (user_message, bot_response) VALUES (?,?)",
            (user, bot),
        )
        conn.commit()


def get_all_bookings() -> List[Dict]:
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT b.id, c.name, c.email, c.phone,
                   b.booking_type, b.date, b.time, b.status, b.created_at
            FROM bookings b
            JOIN customers c ON b.customer_id = c.customer_id
            ORDER BY b.created_at DESC
            """
        )
        rows = cur.fetchall()
    cols = [
        "id",
        "name",
        "email",
        "phone",
        "booking_type",
        "date",
        "time",
        "status",
        "created_at",
    ]
    return [dict(zip(cols, r)) for r in rows]


def search_bookings(term: str) -> List[Dict]:
    like = f"%{term}%"
    with get_conn() as conn:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT b.id, c.name, c.email, c.phone,
                   b.booking_type, b.date, b.time, b.status, b.created_at
            FROM bookings b
            JOIN customers c ON b.customer_id = c.customer_id
            WHERE c.name LIKE ? OR c.email LIKE ?
            ORDER BY b.created_at DESC
            """,
            (like, like),
        )
        rows = cur.fetchall()
    cols = [
        "id",
        "name",
        "email",
        "phone",
        "booking_type",
        "date",
        "time",
        "status",
        "created_at",
    ]
    return [dict(zip(cols, r)) for r in rows]