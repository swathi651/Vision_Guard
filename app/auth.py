
import sqlite3
import hashlib
import os

DB_PATH = "data/vision_guard.db"


def get_connection():
    os.makedirs("data", exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            salt TEXT NOT NULL,
            email TEXT
        )
    """)

    # Add email column to an existing database if needed
    columns = [
        row[1] for row in
        conn.execute("PRAGMA table_info(users)").fetchall()
    ]

    if "email" not in columns:
        conn.execute("ALTER TABLE users ADD COLUMN email TEXT")

    conn.commit()
    conn.close()


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode(),
        salt.encode(),
        200000
    ).hex()


def register_user(username, email, password):
    username = username.strip()
    email = email.strip().lower()

    if not username or not email or not password:
        return False, "Please fill in all fields."

    if "@" not in email or "." not in email.split("@")[-1]:
        return False, "Enter a valid email address."

    salt = os.urandom(16).hex()
    password_hash = hash_password(password, salt)

    conn = get_connection()

    try:
        conn.execute(
            """
            INSERT INTO users
            (username, email, password_hash, salt)
            VALUES (?, ?, ?, ?)
            """,
            (username, email, password_hash, salt)
        )
        conn.commit()
        return True, "Registration successful!"

    except sqlite3.IntegrityError:
        return False, "Username already exists."

    finally:
        conn.close()


def authenticate_user(username, password):
    conn = get_connection()

    result = conn.execute(
        "SELECT password_hash, salt FROM users WHERE username=?",
        (username.strip(),)
    ).fetchone()

    conn.close()

    if result is None:
        return False

    stored_hash, salt = result
    entered_hash = hash_password(password, salt)

    return entered_hash == stored_hash


def get_user_email(username):
    conn = get_connection()

    result = conn.execute(
        "SELECT email FROM users WHERE username=?",
        (username.strip(),)
    ).fetchone()

    conn.close()

    return result[0] if result and result[0] else None
