"""
database.py
-----------
Everything related to storing data lives here: the users table (for login)
and the uploads table (for history). Keeping this separate from app.py means
the rest of the app doesn't need to know HOW data is stored, just that it can
call these functions.
"""

import sqlite3
import hashlib
from datetime import datetime

DB_NAME = "app_data.db"


def get_connection():
    return sqlite3.connect(DB_NAME, check_same_thread=False)


def hash_password(password):
    # We never store plain-text passwords - only their hash.
    return hashlib.sha256(password.encode()).hexdigest()


def init_db():
    """Creates the tables if they don't exist yet, and seeds one demo user."""
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS uploads (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL,
            filename TEXT NOT NULL,
            summary TEXT,
            keywords TEXT,
            important_questions TEXT,
            created_at TEXT
        )
    """)

    # Seed one default login so you can demo immediately.
    cursor.execute("SELECT * FROM users WHERE username = ?", ("student",))
    if not cursor.fetchone():
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("student", hash_password("password123"))
        )

    conn.commit()
    conn.close()


def verify_user(username, password):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT password_hash FROM users WHERE username = ?", (username,))
    row = cursor.fetchone()
    conn.close()

    if row is None:
        return False
    return row[0] == hash_password(password)


def save_upload(username, filename, summary, keywords, important_questions):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO uploads (username, filename, summary, keywords, important_questions, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (username, filename, summary, keywords, important_questions, datetime.now().isoformat()))
    conn.commit()
    conn.close()


def get_user_history(username):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT filename, summary, created_at FROM uploads
        WHERE username = ? ORDER BY created_at DESC
    """, (username,))
    rows = cursor.fetchall()
    conn.close()
    return rows
